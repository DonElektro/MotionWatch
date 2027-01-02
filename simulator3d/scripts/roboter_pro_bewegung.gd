extends "res://scripts/roboter_klassisch_bewegung.gd"
## Roboter-Labor «Vierbeiner Pro»: Bein-Rechnung, Füsse, Gangarten, Rückenlage (roboter_pro_modell.gd, Besitzer 23.12.2026).
## Alles in Metern. Die Füsse rechnen in einem waagrechten Rahmen (Blickrichtung des Körpers); «lage» = +1 normal, −1 auf dem Rücken:
## dort zeigen dieselben Beine um 180° geschwungen auf die andere Seite des Körpers, das Knie behält sein Vorzeichen (in der Skizze
## zeigen die Knie dann zur Mitte).
##   hoehe  = Körpermitte über dem Boden, spreiz = Fuss weiter aussen als die Bein-Ebene
##   knie   = [vorne, hinten]: −1 Knie nach vorne, +1 Knie nach hinten (Werk: vorne nach vorne, hinten nach hinten)
## Fuss: schwebt → waagrecht; setzt auf → weich (er legt sich an Schräge oder Stein an); danach hält er genau diese Lage in der
## Welt, während der Unterschenkel darüber schwenkt.

const ARM = preload("res://scripts/roboter_pro_arm.gd")
const KLETTERN = preload("res://scripts/roboter_pro_klettern.gd")
const SPRUNG = preload("res://scripts/roboter_pro_sprung.gd")
const POSEN_P := [["stehen", "Stehen"], ["ducken", "Ducken"], ["strecken", "Strecken"], ["liegen", "Liegen"]]
const GAENGE_P := [["schritt", "Schritt"], ["trab", "Trab"], ["krabbeln", "Krabbeln"], ["klettern", "Klettern"], ["auto", "Automatisch"]]
const ABLAEUFE_P := [["aufstehen", "Aufstehen"], ["hinlegen", "Hinlegen"], ["winken", "Winken"], ["knie_vorne", "Knie vorne umschalten"],
		["knie_hinten", "Knie hinten umschalten"], ["drehen", "Umdrehen"]]
const BETA_P := {"schritt": 0.80, "trab": 0.55, "krabbeln": 0.80}
const HOEHE := 0.42                    # Körpermitte im Stand: Oberkante 48 cm
const HOEHE_KRABBELN := 0.15           # Oberkante des Körpers 21 cm
const KLETTER_AB := 0.085              # m: higher (or deeper) steps than this he climbs, lower ones he just walks over
const HOEHE_TIEFST := 0.095            # … unter einem niedrigen Balken 15.5 cm
const SPREIZ_KRABBELN := 0.16          # Füsse 33 cm neben der Mitte, die Knie weit aussen
const TRAB_AB := 0.27                  # m/s: ab hier trabt er bei «Automatisch» (zurück in den Schritt unter 0.22)
const NIEDRIG := 0.56                  # m über dem Boden: ein Hindernis tiefer als das -> bei «Automatisch» krabbelt er
const WEICH_S := 0.12                  # s nach dem Aufsetzen legt sich der Fuss an

var knie := [-1.0, 1.0]
var knie_je := {}                      # leg id -> side, while a leg pair changes over (knie_umschalten)
var lage := 1.0
var _fest := false
var _dreh := Vector3.ZERO
var _seite := 0.0                      # s lying on its side
var arm = null
var sprung = null                      # roboter_pro_sprung.gd (nur im Power-Mode)
var kl = null                          # roboter_pro_klettern.gd
var fuss_z := {}                       # leg id -> {schwingt, t, liegt}
var breit := {}                        # leg id -> m beside the middle; changes only while the foot is in the air
var _hh := HOEHE                       # height of the body now (glides to hoehe / HOEHE_KRABBELN)
var decke := 9.0                       # m: height of the lowest thing above the way (last seen)
var _decke_t := 0.0
var _seh_t := 0.0
var _ueberlast := 0.0                  # s
var uneben := 0.0                      # m: how far the ground under the feet is from a plane
var kurs := 0.0                        # heading it keeps while it is not steered (rad)
var kurs_da := false
var fang := 0.10                       # s: how far a landing foot is set in the direction the body runs away to
var _v := Vector3.ZERO                 # speed of the body, smoothed
const KANTE_FREI := 0.05                # m: so weit neben einer Stufenkante setzt er den Fuss beim Schritt auf (Sohle 4 cm)
const KANTE_WEG := [0.0, 0.015, -0.015, 0.03, -0.03, 0.045, -0.045, 0.06, -0.06]
const HAENGT := 0.04                    # m: so weit hinter dem Soll berührt der Fuss etwas: er hängt an einer Stufe
var kante := {}                        # leg id -> m along his way: this shift, kept while the foot stands
var nach := {}                         # leg id -> Vector2: this shift, kept while the foot stands
var sanft := 0.5                       # 0 … 1: how gently the foot comes down (1 = no speed at the end, but it drags)
var mitlauf := 1.0
var wiegen := 0.0                      # 0 … 1: how much the body sways over the standing feet
var umklappen := 0.0                   # > 0: the legs swing through after a fall (s since then)
var umgefallen := 0                    # how often (tests, display)
var nicht_klettern := false            # Auto-Power steuert gerade (roboter_autopower.gd)


func _init() -> void:
	hoehe = HOEHE
	spreiz = 0.0
	tempo = 0.15
	schritt_laenge = 0.14
	schritt_hoehe = 0.05
	arm = ARM.new()
	kl = KLETTERN.new()
	kl.b = self
	sprung = SPRUNG.new()
	sprung.b = self


func posen() -> Array:
	return POSEN_P


func gaenge() -> Array:
	return GAENGE_P


func ablaeufe() -> Array:
	return ABLAEUFE_P


func gang_werk() -> String:
	return "auto"


# ---- Bein-Rechnung ---------------------------------------------------------------------------------------------------------
static func bein(i: int, s: int) -> String:
	return "%d%s" % [i, "l" if s < 0 else "r"]


func bein_ik(i: int, s: int, a: Vector3, ks := 0.0) -> Array:
	"""[hp, hy, kn] in degrees so that the ankle of this leg is at a (body frame, metres); ks = knee side (0 = as set)"""
	var d: Vector3 = a - m.hip(i, s)
	var zo := s * d.z
	var off: float = m.u("huefte_versatz")
	var L := lage * sqrt(maxf(1.0e-6, d.y * d.y + zo * zo - off * off))
	var th := wrapf(atan2(zo, -d.y) - atan2(off, L), -PI, PI)
	var l1: float = m.u("oberschenkel")
	var l2: float = m.u("unterschenkel")
	var r := clampf(sqrt(d.x * d.x + L * L), absf(l1 - l2) + 0.002, l1 + l2 - 0.0005)
	var k := signf(ks if ks != 0.0 else float(knie_je.get(bein(i, s), knie[i]))) * acos(clampf((r * r - l1 * l1 - l2 * l2) / (2.0 * l1 * l2), -1.0, 1.0))
	var h := rad_to_deg(atan2(d.x, L) - atan2(l2 * sin(k), l1 + l2 * cos(k)))
	return [rad_to_deg(th), _nah_hy(h, i, s), rad_to_deg(k)]


func _nah_hy(h: float, i: int, s: int) -> float:
	"""the same angle, as near as possible to where the hip is now (it turns freely past the body, ± 270°)"""
	var best := wrapf(h, -180.0, 180.0)
	if _fest:                                              # (ready poses: always the same turn, room to both ends)
		return best
	var ref: float = m.servos[m.servo_index("hy" + bein(i, s))]["cmd"]
	for k in [-360.0, 360.0]:
		if absf(best + k) <= 268.0 and absf(best + k - ref) < absf(best - ref):
			return best + k
	return best


func bein_fk(i: int, s: int, hp: float, hy: float, kn: float) -> Vector3:
	"""ankle in the body frame (the same maths as roboter_pro_modell.fk)"""
	var a := deg_to_rad(hy)
	var b := deg_to_rad(hy + kn)
	var l1: float = m.u("oberschenkel")
	var l2: float = m.u("unterschenkel")
	var q := Vector3(l1 * sin(a) + l2 * sin(b), -l1 * cos(a) - l2 * cos(b), s * float(m.u("huefte_versatz")))
	return m.hip(i, s) + Basis(Vector3.RIGHT, deg_to_rad(-s * hp)) * q


func knie_punkt(i: int, s: int, hp: float, hy: float) -> Vector3:
	"""the knee in the body frame"""
	var a := deg_to_rad(hy)
	var l1: float = m.u("oberschenkel")
	return m.hip(i, s) + Basis(Vector3.RIGHT, deg_to_rad(-s * hp)) * Vector3(l1 * sin(a), -l1 * cos(a), s * float(m.u("huefte_versatz")))


func _setze(d: Dictionary, i: int, s: int, a: Vector3, ks := 0.0) -> void:
	var w := bein_ik(i, s, a, ks)
	var id := bein(i, s)
	d["hp" + id] = w[0]
	d["hy" + id] = w[1]
	d["kn" + id] = w[2]
	d["fk" + id] = wrapf(-float(w[1]) - float(w[2]) + (0.0 if lage > 0.0 else 180.0), -180.0, 180.0)      # (only for placing: the sole level)
	d["fn" + id] = clampf(s * float(w[0]), -50.0, 50.0)
	d["fd" + id] = 0.0


func stand_z(extra := 0.0) -> float:
	"""ankle beside the middle of the body (m)"""
	return float(m.u("huefte_z")) + float(m.u("huefte_versatz")) + spreiz + extra


func stand_foot(s: int, h := -1.0) -> Vector3:
	var hh: float = hoehe if h < 0.0 else h
	return Vector3(0, float(m.u("fuss_hoehe")) - hh, s * stand_z())


func spur_gehen() -> float:
	return 2.0 * stand_z()


func set_spur_gehen(v: float) -> void:
	spreiz = clampf(v * 0.5 - float(m.u("huefte_z")) - float(m.u("huefte_versatz")), -0.05, 0.22)


# ---- Haltungen ---------------------------------------------------------------------------------------------------------------
func pose(name: String) -> Dictionary:
	var d := {}
	var h := hoehe
	var ex := 0.0
	var x := 0.0
	_fest = true
	match name:
		"ducken":
			h = 0.24
			ex = 0.04
		"strecken":
			h = 0.468
		"liegen":
			h = float(m.u("halbe_hoehe")) + 0.004
			ex = 0.03
			x = 0.20
	for i in range(2):
		for s in [-1, 1]:
			var aus := -float(knie[i]) * lage                 # lying: the feet on the side where the knee points
			_setze(d, i, s, Vector3(m.leg_x(i) + aus * x, lage * (float(m.u("fuss_hoehe")) - h), s * stand_z(ex)))
	_fest = false
	return d


func start_ablauf(name: String) -> void:
	goal = null
	if umklappen > 0.0 or mode in ["umdrehen", "prog", "sprung"]:     # (first finish that)
		return
	_hand_weg()
	match name:
		"aufstehen":
			seq = [{"t": 1.5, "pose": pose("liegen")}, {"t": 2.0, "pose": pose("stehen")}]
		"hinlegen":
			seq = [{"t": 2.0, "pose": pose("liegen")}]
		"winken":
			_prog_start(_winken())
			seq_name = name
			return
		"knie_vorne", "knie_hinten":
			knie_umschalten(0 if name == "knie_vorne" else 1)
			seq_name = name
			return
		"drehen":
			umdrehen()
			return
		_:
			return
	seq_name = name
	seq_i = 0
	seq_t = 0.0
	mode = "ablauf"
	_seq_from = m.targets()


func von_hand(id: String) -> void:
	"""one joint is moved with its slider: that foot / the arm leaves its own control"""
	mode = ""
	if id in ["ay", "ah", "ak"]:
		arm.art = "hand"
	elif id.left(1) == "f" and m.fuss.has(id.substr(2)):
		m.fuss[id.substr(2)]["art"] = "hand"


func nur_fuesse(dt: float) -> void:
	"""«Körper verschieben» moves the legs itself: only the feet and the arm"""
	arm.m = m
	arm.kopf = lage < 0.0
	_fuesse(dt)
	arm.step(dt, 0.0)


func leg_ik_paar(i: int, s: int, sohle: Vector3) -> Array:
	"""[hy, hp, kn] for the sole in the frame of the leg pair (Körper verschieben); [] = out of reach"""
	var a := sohle + Vector3(m.leg_x(i), lage * float(m.u("fuss_hoehe")), 0)
	var d: Vector3 = a - m.hip(i, s)
	if sqrt(maxf(0.0, d.length_squared() - pow(float(m.u("huefte_versatz")), 2.0))) > (float(m.u("oberschenkel")) + float(m.u("unterschenkel"))) * 0.99:
		return []
	var w := bein_ik(i, s, a)
	return [w[1], w[0], w[2]]


func _hand_weg() -> void:
	"""the feet (and the arm) go back to their own control"""
	for k in m.fuss:
		m.fuss[k]["art"] = "welt"
	if arm.art == "hand":
		arm.art = "auto"


# ---- Programme im Stand: Gewicht verlagern, ein Bein heben ---------------------------------------------------------------------
var prog := []                         # [{t, last: Vector2 (weight, m), bein: id, p: Vector3 (ankle from the hip, level), ks}]
var prog_i := 0
var _weiter := false
var prog_t := 0.0
var _pg := {}                          # state at the start of this part: {last, p: {id -> Vector3}}


func _prog_start(liste: Array) -> void:
	prog = liste
	prog_i = 0
	prog_t = 0.0
	mode = "prog"
	wiegen = 0.0
	_amp = 0.0
	_hh = hoehe
	breit = {}
	var p := {}
	var bx: Transform3D = m.body_xf().orthonormalized()
	var k := Basis(Vector3.RIGHT, 0.0 if lage > 0.0 else PI)
	for i in range(2):
		for s in [-1, 1]:
			p[bein(i, s)] = k * (bx.affine_inverse() * m.knoechel(i, s) - m.hip(i, s))
	_pg = {"last": Vector2.ZERO, "p": p}


func _stand_p(i: int, s: int) -> Vector3:
	"""ankle from the hip (level frame) when it stands"""
	return Vector3(0, float(m.u("fuss_hoehe")) - hoehe, s * lage * (stand_z() - float(m.u("huefte_z"))))


func _gegen(i: int, q: int) -> Vector2:
	"""the weight over the other three feet: x fore, y right (level frame); q = side in the level frame"""
	return Vector2(-m.leg_x(i) / 3.0, -q * stand_z() / 3.0) * 1.05


func _prog_step(dt: float) -> void:
	if prog_i >= prog.size():
		mode = ""
		if _weiter and cmd != Vector3.ZERO:                 # (he changed the knees on his way: go on)
			_weiter = false
			start_gang(gang)
			return
		_weiter = false
		apply(pose("stehen"))
		return
	var e: Dictionary = prog[prog_i]
	prog_t += dt
	var k := clampf(prog_t / float(e["t"]), 0.0, 1.0)
	k = k * k * (3.0 - 2.0 * k)
	var last: Vector2 = (_pg["last"] as Vector2).lerp(e.get("last", _pg["last"]), k)
	var d := {}
	var kb := Basis(Vector3.RIGHT, 0.0 if lage > 0.0 else PI)
	for i in range(2):
		for s in [-1, 1]:
			var id := bein(i, s)
			var luft: bool = e.get("bein", "") == id
			var a: Vector3 = _pg["p"][id]
			var b: Vector3 = e["p"] if luft else _stand_p(i, s) - Vector3(last.x, 0, last.y)
			var p := a.lerp(b, k) if luft else (a.lerp(b, k) if prog_i == 0 else b)
			if luft and e.has("fn"):
				p = (e["fn"] as Callable).call(prog_t)
			if fuss_z.has(id):
				fuss_z[id]["schwingt"] = luft and not bool(e.get("ab", false))
			_setze_gang(d, i, s, m.hip(i, s) + kb * p)
	apply(d)
	if prog_t >= float(e["t"]):
		if e.has("knie"):
			knie_je[e["bein"]] = e["knie"]
		var np := {}
		for i in range(2):
			for s in [-1, 1]:
				var id := bein(i, s)
				np[id] = (e["p"] if not e.has("fn") else (e["fn"] as Callable).call(prog_t)) if e.get("bein", "") == id else _stand_p(i, s) - Vector3(last.x, 0, last.y)
		_pg = {"last": last, "p": np}
		prog_i += 1
		prog_t = 0.0


func knie_umschalten(i: int) -> void:
	"""the knees of this leg pair to the other side, one leg after the other: weight away, lift and spread the leg until it is
	straight, knee through 0°, set it down again"""
	var neu := -float(knie[i])
	var l := []
	for q in [-1, 1]:
		var s := int(q * lage)
		var g := _gegen(i, q)
		var st := _stand_p(i, s)
		var L: float = m.u("oberschenkel") + m.u("unterschenkel")
		var off: float = m.u("huefte_versatz")
		var y := st.y + 0.07
		var weit := Vector3(0, y, q * sqrt(maxf(0.0, L * L + off * off - y * y)))         # the straight leg, beside the body
		l.append({"t": 0.6, "last": g})
		l.append({"t": 0.6, "last": g, "bein": bein(i, s), "p": weit, "knie": neu})
		l.append({"t": 0.25, "last": g, "bein": bein(i, s), "p": weit})
		l.append({"t": 0.6, "last": g, "bein": bein(i, s), "p": st - Vector3(g.x, 0, g.y), "ab": false})
		l.append({"t": 0.15, "last": g})
	l.append({"t": 0.6, "last": Vector2.ZERO})
	knie[i] = neu
	for s in [-1, 1]:
		knie_je[bein(i, s)] = -neu                           # (each leg changes when it is straight)
	_prog_start(l)


func _winken() -> Array:
	var s := int(lage)                                      # the front leg on the right
	var g := _gegen(0, 1)
	var hoch := Vector3(0.30, 0.10, 0.10)
	return [{"t": 0.8, "last": g}, {"t": 0.8, "last": g, "bein": bein(0, s), "p": hoch},
			{"t": 2.4, "last": g, "bein": bein(0, s), "p": hoch, "fn": func(t: float): return hoch + Vector3(0, 0.03 * sin(t * 5.0), 0.09 * sin(t * TAU / 0.8))},
			{"t": 0.9, "last": g, "bein": bein(0, s), "p": _stand_p(0, s) - Vector3(g.x, 0, g.y)}, {"t": 0.6, "last": Vector2.ZERO}]


# ---- Umdrehen: vom Rücken auf die Oberseite (oder zurück) ------------------------------------------------------------------------
var _um_t := 0.0
var _um_von := {}
var _um_fuss := {}


func umdrehen() -> void:
	"""lies down, folds the legs of one side, the legs of the other side push the body over; the rest is «Umfallen»"""
	seq_name = "drehen"
	mode = "umdrehen"
	_um_t = 0.0
	_um_von = m.targets()
	arm.art = "mulde"
	_sturz = 6.0


func _umdrehen_step(dt: float) -> void:
	_um_t += dt
	_sturz = maxf(_sturz, 0.5)
	var d := {}
	if umklappen > 0.0:
		return
	if _um_t < 1.6:                                         # down
		var z := pose("liegen")
		var e := smoothstep(0.0, 1.5, _um_t)
		for k in z:
			if str(k).substr(0, 2) in ["hp", "hy", "kn"]:
				d[k] = lerpf(float(_um_von.get(k, 0.0)), float(z[k]), e)
		apply(d)
		return
	var rt := int(lage)                                    # the side on the right in the level frame pushes
	var bh: float = m.u("halbe_hoehe")
	var t2 := _um_t - 1.6
	# wanted roll of the body: 0 lying … 100° over its left edge
	var phi := deg_to_rad(96.0) * smoothstep(0.7, 2.6, t2)
	var auf := smoothstep(2.7, 3.4, t2)                     # on its side: the lower legs stretch out along the floor …
	var druck := smoothstep(3.3, 4.3, t2)                   # … and press down: that tips it over
	var kante := -(float(m.u("huefte_z")) + float(m.u("huefte_versatz")) + 0.02)
	for i in range(2):
		var fern := bein(i, -rt)                             # these lie along the side of the body, folded together
		var w := smoothstep(0.0, 0.7, t2)
		var z := pose("liegen")
		var innen := 90.0 if i == 1 else -90.0
		var hy0 := float(z["hy" + fern])
		var hz := innen
		for kk in [-360.0, 360.0]:
			if absf(innen + kk - hy0) < absf(hz - hy0) and absf(innen + kk) <= 268.0:
				hz = innen + kk
		d["hp" + fern] = lerpf(float(z["hp" + fern]), 0.0, w) + 65.0 * druck
		var unten := 0.0 if lage > 0.0 else signf(hz) * 180.0   # the leg points to where the floor was
		d["hy" + fern] = lerpf(lerpf(hy0, hz, w), unten, auf)
		d["kn" + fern] = lerpf(lerpf(float(z["kn" + fern]), signf(float(z["kn" + fern])) * 172.0, w), 0.0, auf)
		# the pushing leg: its foot stays on the floor beside the body while the body turns over the far edge
		var fx: float = m.leg_x(i) + (-0.03 if i == 0 else 0.03)
		var fz: float = lerpf(stand_z(0.03), 0.20, smoothstep(0.0, 0.7, t2)) - 0.10 * smoothstep(1.3, 2.6, t2)
		var fuss_w := Vector3(fx, float(m.u("fuss_hoehe")), fz)
		var K := Vector3(0, 0, kante)                       # the edge it turns over, on the floor
		var R := Basis(Vector3.RIGHT, -phi)
		var mitte := K + R * (Vector3(0, bh, -kante) - Vector3.ZERO)
		var kb := R * Basis(Vector3.RIGHT, 0.0 if lage > 0.0 else PI)
		_setze_gang(d, i, rt, kb.inverse() * (fuss_w - mitte))
		if fuss_z.has(fern):
			fuss_z[fern]["schwingt"] = true
	apply(d)
	if t2 > 6.5:                                            # did not work: stand up again as it lies
		mode = ""
		umklappen = 0.001
		_uk_von = m.targets()


func start_gang(g: String) -> void:
	if umklappen > 0.0 or mode in ["umdrehen", "prog", "sprung"]:     # first finish that; the gait comes afterwards
		var ids := gaenge().map(func(x): return x[0])
		gang = g if g in ids else "auto"
		return
	if mode != "gang":
		_hand_weg()
		wiegen = 0.0
		_amp = 0.0
		var bx: Transform3D = m.body_xf()
		for i in range(2):                                 # the feet stay where they stand
			for s in [-1, 1]:
				breit[bein(i, s)] = clampf(absf((bx.affine_inverse() * m.knoechel(i, s)).z), 0.10, 0.42)
		_hh = clampf(bx.origin.y - _ground_at(bx.origin, bx.origin.y, bx.origin.y - hoehe), HOEHE_KRABBELN, 0.46)
	super.start_gang(g)


func _stoss_aus() -> void:
	m.stoss = 1.0
	m.stoss_kraft = 1.0


func springen(satz := {}) -> bool:
	"""weit und hoch, nur im Power-Mode; mit Fahrbefehl nach vorne, ohne senkrecht hoch"""
	if not bool(m.power) or umklappen > 0.0 or lage < 0.0 or mode in ["umdrehen", "prog", "sprung"]:
		return false
	goal = null
	_hand_weg()
	sprung.nimm(satz)
	sprung.start()
	return true


# ---- Können für Auto-Power (Schnittstelle: Kopf von roboter_autopower.gd) --------------------------------------------------------
func koennen() -> Dictionary:
	"""gemessen 30.12.2026 im ganzen Ablauf (Anlauf, Sprung, weitergehen), je 6 gestörte Läufe bei 1 ×, 2 × und 4 ×: 0.35 m hinauf und über eine
	12 cm dicke Mauer von 0.25 m immer beim ersten Sprung und ohne Sturz; bei 0.30 m kommt er auch immer hinüber, fiel aber in 2 von 18 Läufen
	um. Bis 1.3 × versucht er es, höchstens zweimal"""
	return {"hinauf": 0.35, "drueber": 0.25, "drueber_tiefe": 0.16, "versucht": 1.3}


func koennen_abstand(art: String, h: Dictionary) -> float:
	return sprung.satz_fuer(art, h)["ab"]


func koennen_start(art: String, h: Dictionary) -> bool:
	cmd = Vector3(0, 1, 0)
	return springen(sprung.satz_fuer(art, h))


func koennen_laeuft() -> bool:
	return mode == "sprung" or umklappen > 0.0


func koennen_fertig(art: String) -> void:
	"""oben angekommen: die Hinterfüsse stehen nahe an der Kante, die ersten Schritte Tritt für Tritt"""
	if art == "hinauf":
		klettert = true
		_kletter_t = 5.0


func koennen_bereit() -> bool:
	"""nach einem Sturz: zuerst auf die Oberseite drehen"""
	if umklappen > 0.0 or mode == "umdrehen":
		return false
	if lage < 0.0:
		umdrehen()
		return false
	return true


func stop() -> void:
	if mode == "sprung" and sprung.in_luft():
		sprung.weiter = false                              # (he cannot stop in the air: he lands first)
		return
	_stoss_aus()
	mode = ""
	seq = []
	seq_name = ""
	goal = null
	drive = 0.0
	turn = 0.0
	keys = Vector2.ZERO
	cmd = Vector3.ZERO
	side = 0.0
	_amp = 0.0
	if umklappen <= 0.0:
		_hand_weg()
		knie_je = {}
		apply(pose("stehen"))


# ---- jeder Schritt -------------------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if m == null or not m.built_ok:
		return
	arm.m = m
	_lage_pruefen(dt)
	if umklappen > 0.0:
		_umklappen_step(dt)
	elif mode == "prog":
		_prog_step(dt)
	elif mode == "umdrehen":
		_umdrehen_step(dt)
	elif mode == "sprung":
		sprung.step(dt)
	else:
		super.step(dt)
	_fuesse(dt)
	var v := Vector2(drive, side)
	if mode != "gang" or umklappen > 0.0:
		kl.an = false
	arm.kopf = lage < 0.0
	arm.step(dt, rad_to_deg(atan2(v.y, v.x)) if mode == "gang" and v.length() > 0.2 and drive > -0.2 else 0.0)


func _fuesse(dt: float) -> void:
	"""attitude of the four feet: level in the air, soft when they touch down, then held in the world"""
	for i in range(2):
		for s in [-1, 1]:
			var id := bein(i, s)
			var f: Dictionary = m.fuss[id]
			if f["art"] == "hand":
				continue
			var z: Dictionary = fuss_z.get(id, {})
			if z.is_empty():
				z = {"schwingt": false, "t": 0.0, "liegt": false}
				fuss_z[id] = z
			var kontakt: bool = m.foot_contact(i, s)
			if z["schwingt"] or not kontakt:
				var x: Vector3 = m.frame_of(f["ui"]).basis.x
				x.y = 0.0
				x = x.normalized() if x.length() > 0.2 else Vector3.RIGHT
				f["soll"] = Basis(x, Vector3.UP, x.cross(Vector3.UP))
				f["kp"] = m.FUSS_KP
				z["t"] = 0.0
				z["liegt"] = false
			elif not z["liegt"]:
				z["t"] = float(z["t"]) + dt
				f["soll"] = m.frame_of(f["bi"]).basis.orthonormalized()
				f["kp"] = m.FUSS_KP_WEICH
				if float(z["t"]) >= WEICH_S:
					z["liegt"] = true
					f["kp"] = m.FUSS_KP


# ---- Gangarten -------------------------------------------------------------------------------------------------------------------
func phase_of(g: String, i: int, s: int) -> float:
	var left := s < 0
	if g == "trab":
		return 0.0 if (i == 0) == left else 0.5
	if i == 1:                                             # Schritt / Krabbeln: hinten links, vorne links, hinten rechts, vorne rechts
		return 0.0 if left else 0.5
	return 0.25 if left else 0.75


func _auto_gang(speed: float) -> String:
	"""by the obstacle above, the ground and the speed"""
	if _decke_t > 0.0:
		return "krabbeln"
	var ab := TRAB_AB if gang_now != "trab" else TRAB_AB - 0.05
	return "trab" if speed > ab and uneben < 0.035 and _ueberlast < 1.0 else "schritt"


func _umsehen(dt: float, lvl: Basis, po: Vector3, richt: Vector2) -> void:
	"""a few times a second: is there something low above the way? how uneven is the ground? too much load for long?"""
	_ueberlast = clampf(_ueberlast + (dt if m.dauerlast() > 2.6 else -dt * 0.5), 0.0, 3.0)
	_decke_t = maxf(0.0, _decke_t - dt)
	_seh_t -= dt
	if _seh_t > 0.0:
		return
	_seh_t = 0.1
	var v := richt.normalized() if richt.length() > 0.05 else Vector2.ZERO
	var boden := po.y - _hh
	var tief := 9.0
	# every 4 cm from behind the body to well ahead of it (a beam can be thin); the ground is followed from sample to sample, so
	# that a slope never counts as something above him
	for q in ([-0.12, 0.12] if absf(v.x) >= absf(v.y) else [-0.3, 0.3]):
		var s2: Vector3 = lvl * (Vector3(-v.y, 0, v.x) if v != Vector2.ZERO else Vector3.BACK) * float(q)
		for richtung in [1, -1]:
			var hb := _ground_at(po + s2, po.y, boden)
			for n in range(0, 20 if richtung > 0 else 10):
				var a: float = n * 0.04 * float(richtung)
				if v == Vector2.ZERO and a > 0.4:
					break
				var p2: Vector3 = po + lvl * (Vector3(v.x, 0, v.y) if v != Vector2.ZERO else Vector3.RIGHT) * a + s2
				hb = _ground_at(p2, hb + 0.13, hb - 0.05)
				var u := Vector3(p2.x, hb + 0.10, p2.z)
				var hit: Dictionary = m.strahl(u, u + Vector3(0, NIEDRIG - 0.10, 0))
				if not hit.is_empty() and (hit["normal"] as Vector3).y < -0.5:
					tief = minf(tief, float((hit["position"] as Vector3).y) - hb)
	if tief < 1.0:
		decke = tief
		_decke_t = 0.6


func _gang_step(dt: float) -> void:
	if nicht_klettern:                                     # Auto-Power: er geht aussen herum oder nimmt Anlauf (Nr. sim-68)
		klettert = false
	elif gang == "auto" or gang == "klettern":
		_vorschau(dt)
	if (gang == "klettern" and not nicht_klettern) or (gang == "auto" and klettert):
		if knie_auto and not kl.an and _knie_passend():
			return                                         # (first the knees, then it goes on by itself)
		_klettern_step(dt)
		if kl.teil == "halt" and knie_auto and _knie_passend():
			kl.an = false
		return
	kl.an = false
	var want := cmd
	if goal != null and cmd == Vector3.ZERO:
		want = _plan_goal()
	side = move_toward(side, want.x, dt * 2.0)
	drive = move_toward(drive, want.y, dt * 2.0)
	turn = move_toward(turn, want.z, dt * 1.5)
	var vx := drive * tempo * flott
	var vz := -side * tempo * flott
	var foot_z := 0.0                                      # (mean of the four feet: they change one after the other)
	for i in range(2):
		for s in [-1, 1]:
			foot_z += float(breit.get_or_add(bein(i, s), clampf(absf((m.body_xf().affine_inverse() * m.knoechel(i, s)).z), 0.10, 0.42))) * 0.25
	var om := turn * tempo * flott / Vector2(m.leg_x(0), foot_z).length()
	var bx: Transform3D = m.body_xf()
	var fx := bx.basis.x
	fx.y = 0.0
	fx = fx.normalized() if fx.length() > 0.1 else Vector3.RIGHT
	var lvl := Basis(fx, Vector3.UP, fx.cross(Vector3.UP))
	var richt := atan2(-fx.z, fx.x)
	if absf(turn) > 0.02 or absf(drive) + absf(side) < 0.05 or not kurs_da:
		kurs = richt
		kurs_da = true
	else:                                                  # straight on: keep the heading (feet always slip a little)
		om += clampf(angle_difference(richt, kurs) * 1.5, -0.4, 0.4)
	var speed := 0.0
	for i in range(2):
		for s in [-1, 1]:
			speed = maxf(speed, Vector2(vx + om * s * foot_z, vz - om * m.leg_x(i)).length())
	_umsehen(dt, lvl, bx.origin, Vector2(vx, vz))
	gang_now = _auto_gang(speed) if gang == "auto" or gang == "klettern" else gang
	var kr := gang_now == "krabbeln"
	var h_ziel := hoehe
	if kr:                                                 # as low as the obstacle asks for (body 12 cm high, 1.5 cm to spare)
		h_ziel = HOEHE_KRABBELN if _decke_t <= 0.0 else clampf(decke - 0.075, HOEHE_TIEFST, HOEHE_KRABBELN)
	_hh = move_toward(_hh, h_ziel, dt * 0.24)
	var bremse_ := clampf(1.0 - (_hh - h_ziel - 0.01) / 0.08, 0.15, 1.0) if kr else (0.6 if _hh < hoehe - 0.05 else 1.0)
	vx *= bremse_                                           # (slow until it is low enough / up again)
	vz *= bremse_
	arm.flach = _hh < 0.32
	var foot_ziel := stand_z() + ((SPREIZ_KRABBELN - spreiz) if kr else 0.0)
	var beta: float = BETA_P.get(gang_now, 0.8)
	var amax := schritt_laenge * 0.5
	# first the body begins to sway, only then the feet lift; at the end the other way round
	# (also on the spot, when the feet have to go somewhere else: wider for crawling)
	var setzen := false
	for k in breit:
		if absf(float(breit[k]) - foot_ziel) > 0.012:
			setzen = true
	var geht := speed > 0.004 or setzen
	wiegen = move_toward(wiegen, 1.0 if geht or _amp > 0.0 else 0.0, dt * 1.6)
	_amp = move_toward(_amp, amax if geht and wiegen >= 1.0 else 0.0, dt * amax * 2.0)
	var T := 1.0
	if wiegen > 0.0:
		T = clampf(2.0 * amax / (beta * maxf(speed, 0.01)), 0.32, 0.50 if gang_now == "trab" else 4.0)
		phase = fposmod(phase + dt / T, 1.0)
	var kamp := clampf(_amp / maxf(amax, 1e-4), 0.0, 1.0)
	var lift := (minf(schritt_hoehe, 0.04) if kr else schritt_hoehe) * kamp
	var hh := _hh
	var fh: float = m.u("fuss_hoehe")
	var ydes := []
	for i in range(2):
		var po: Vector3 = m.segment_xf(i).origin
		if not anpassen:
			ydes.append(po.y)
			continue
		var gs := 0.0
		for s in [-1, 1]:
			gs += _ground_at(po + lvl * Vector3(0, 0, s * foot_z), po.y + 0.04, po.y - hh)
		ydes.append(maxf(gs * 0.5, _ground_at(po, po.y, po.y - hh) + float(m.u("halbe_hoehe")) + 0.02 - hh) + hh)
	var gy := []
	for i in range(2):
		for s in [-1, 1]:
			gy.append(m.foot_world(i, int(s * lage)).y if not bool((fuss_z.get(bein(i, int(s * lage)), {}) as Dictionary).get("schwingt", false)) else INF)
	if gy.all(func(q): return q < 1.0e6):
		uneben = lerpf(uneben, absf(gy[0] - gy[1] - gy[2] + gy[3]) * 0.5, 0.1)
	schieben = _wiegen_bei(gang_now, beta, T, hh, foot_z) * wiegen
	_v = _v.lerp(lvl.inverse() * m.torso_tempo(), clampf(dt * 20.0, 0.0, 1.0))
	var weg := (Vector2(_v.x - vx, _v.z - vz) * fang * (1.0 if gang_now == "trab" else 0.0)).limit_length(0.07) * kamp
	var d := {}
	stuetz_fuesse = 0
	# the wanted attitude of the body: along the ground, not rolled (on its back: turned over); the standing legs are placed for
	# THAT attitude, so they push the body back to it - with the real attitude they would keep any tilt. The swinging leg uses the
	# real one: its foot has to come down where the ground is.
	var nick := clampf(atan2(float(ydes[0]) - float(ydes[1]), m.leg_x(0) - m.leg_x(1)), -0.6, 0.6)
	var soll := Basis(Vector3.BACK, nick) * Basis(Vector3.RIGHT, 0.0 if lage > 0.0 else PI)
	var ist := lvl.inverse() * bx.basis.orthonormalized()
	var ym := (float(ydes[0]) + float(ydes[1])) * 0.5
	for i in range(2):
		var xi: float = m.leg_x(i)
		var po: Vector3 = m.segment_xf(i).origin
		for q in [-1, 1]:
			var s := int(q * lage)                           # on its back the left legs are on the right
			var id := bein(i, s)
			var vf := Vector2(vx + om * q * foot_z, vz - om * xi)
			var a2 := vf * beta * T * 0.5
			if a2.length() > amax:
				a2 = a2.normalized() * amax
			a2 *= kamp
			var u := fposmod(phase - phase_of(gang_now, i, q), 1.0)
			var sw := 1.0 - beta
			var off := Vector2.ZERO
			var y := 0.0
			var runter := false
			var schwingt := u < sw and kamp >= 0.02
			if not schwingt:
				off = a2 * (1.0 - 2.0 * (u - sw) / beta) if u >= sw else Vector2.ZERO
				stuetz_fuesse += 1
			else:
				var w := u / sw
				runter = w > 0.6
				# the foot leaves and lands with the speed of the ground under the body, and it comes down gently (no blow)
				var mm := -2.0 * sw / beta * mitlauf
				off = a2 * ((1.0 - w) * (1.0 - w) * (-(1.0 + 2.0 * w) + w * mm) + w * w * ((3.0 - 2.0 * w) - (1.0 - w) * mm))
				y = lift * (smoothstep(0.0, 0.4, w) if w < 0.4 else lerpf(1.0 - pow((w - 0.4) / 0.6, 2.0), 0.5 + 0.5 * cos(PI * (w - 0.4) / 0.6), sanft))
			var na: Vector2 = nach.get(id, Vector2.ZERO)
			if schwingt:
				na = na.lerp(weg, clampf(dt * 25.0, 0.0, 1.0))
				breit[id] = lerpf(float(breit[id]), foot_ziel, clampf(dt * 18.0, 0.0, 1.0))
				if gang_now == "schritt" and anpassen and u / sw < 0.85:
					var dorthin := Vector2(vx, vz) * (1.0 - u / sw) * sw * T      # (so weit kommt der Körper noch, bis der Fuss aufsetzt)
					var ziel_f := po + lvl * Vector3(a2.x + na.x - schieben.x + dorthin.x, 0.0, q * float(breit[id]) + a2.y + na.y - schieben.y + dorthin.y)
					kante[id] = move_toward(float(kante.get(id, 0.0)), _neben_kante(ziel_f, fx, po.y, float(ydes[i]) - hh), dt * 0.6)
				elif gang_now != "schritt":
					kante[id] = 0.0
			nach[id] = na
			na.x += float(kante.get(id, 0.0))
			off += na
			var f := Vector3(off.x - schieben.x, 0.0, q * float(breit[id]) + off.y - schieben.y)
			if anpassen:
				var gf := _ground_at(po + lvl * f, po.y, float(ydes[i]) - hh)
				if schwingt:                                # over what lies in the way: the highest ground just ahead of the sole
					var vor := Vector3(vf.x, 0, vf.y).normalized() * 0.055 if vf.length() > 0.01 else Vector3.ZERO
					var hier: Vector3 = m.knoechel(i, s)
					var gm := maxf(_ground_at(hier + lvl * vor, po.y, gf), _ground_at(hier, po.y, gf))
					if gm > gf + 0.008:
						y = maxf(y, gm - gf + 0.02 * minf(1.0, y / maxf(0.3 * lift, 1e-3)))
				f.y = gf + fh - float(ydes[i]) + y
			else:
				f.y = fh - hh + y
			if schwingt and runter and m.foot_contact(i, s):      # touched down early (stone, step): it stays there
				var kn: Vector3 = m.knoechel(i, s)
				if gang_now == "schritt" and u / sw < 0.95 and (po + lvl * f - kn).dot(fx) * signf(vx) > HAENGT:
					f.y = maxf(f.y, kn.y - float(ydes[i]) + 0.03)      # he hangs on the edge of a step: over it, not a short step
				else:
					f.y = maxf(f.y, kn.y - float(ydes[i]))
					schwingt = false
			if fuss_z.has(id):
				fuss_z[id]["schwingt"] = schwingt
			var rel := Vector3(xi + f.x, f.y + float(ydes[i]) - ym, f.z)       # from the middle of the body, level frame
			_setze_gang(d, i, s, (ist if schwingt else soll).inverse() * rel)
	apply(d)


func _neben_kante(p: Vector3, fx: Vector3, oben: float, sonst: float) -> float:
	"""m along his way: how far the landing foot has to move so that the whole sole lies on one step (on an edge it slips off)"""
	for v in KANTE_WEG:
		var g := []
		for k in [-1.0, 0.0, 1.0]:
			g.append(_ground_at(p + fx * (float(v) + k * KANTE_FREI), oben, sonst))
		if absf(g[0] - 2.0 * g[1] + g[2]) < 0.02:              # (a slope is no edge)
			return v
	return 0.0


func _stuetz_mitte(g: String, beta: float, ph: float, foot_z: float) -> Vector2:
	"""middle of the standing feet at this phase (x fore, y right), softly blended when a foot changes"""
	var width := clampf(1.0 - beta + 0.08, 0.15, 0.5)
	var cen := Vector2.ZERO
	var wsum := 0.0
	for i in range(2):
		for q in [-1, 1]:                                  # q = side in the level frame (+1 = right as it walks now)
			var mid := fposmod(ph - phase_of(g, i, q) - (1.0 - beta) * 0.5, 1.0)
			mid = minf(mid, 1.0 - mid)
			var wgt := clampf(mid / width, 0.0, 1.0)
			cen += Vector2(m.leg_x(i), q * foot_z) * wgt
			wsum += wgt
	return cen / wsum if wsum > 0.01 else Vector2.ZERO


func _wiegen_bei(g: String, beta: float, T: float, h: float, foot_z: float) -> Vector2:
	"""where the body has to be so that the load - mass forces of the swaying included - stays over the standing feet:
	c − (h/g)·c'' = middle of the standing feet; periodic, so c is that middle smoothed with exp(−|t|/τ), τ = √(h/g)"""
	var tau := sqrt(maxf(h, 0.05) / 9.81)
	var c := Vector2.ZERO
	var sum := 0.0
	const N := 9
	for k in range(-N, N):
		var t := (k + 0.5) / N * 4.0 * tau
		var w := exp(-absf(t) / tau)
		c += _stuetz_mitte(g, beta, phase + t / T, foot_z) * w
		sum += w
	return c / sum


# ---- was liegt vor ihm? Klettern und Knie automatisch ---------------------------------------------------------------------------------
var _kletter_t := 0.0                  # s he goes on climbing at least
var spur := false                      # (tests: say why he starts to climb)
var klettert := false                  # «Automatisch»: he is climbing now (a step the walk does not manage)
var knie_auto := true                  # the knees by the obstacle: up = pointing away from it, down = pointing to it
var stufe_vorn := 0.0                  # m: the first jump of the ground ahead (+ up, − down; 0 = none)
var mauer := INF                       # m to the next thing ahead that is too high for him
var unter_mir := 0.0                   # m: the highest jump under the body
var _vor_t := 0.0
var _vor_richt := 1.0


func _vorschau(dt: float) -> void:
	"""ten times a second: jumps of the ground from the body to 70 cm ahead in the walking direction"""
	_vor_t -= dt
	if _vor_t > 0.0:
		return
	_vor_t = 0.1
	var v := Vector2(cmd.y, -cmd.x)
	if v.length() < 0.15:
		return
	v = v.normalized()
	_vor_richt = signf(v.x) if absf(v.x) > 0.5 else 0.0
	var bx: Transform3D = m.body_xf()
	var ri := atan2(-bx.basis.x.z, bx.basis.x.x)
	var l := Basis(Vector3.UP, ri)
	var fw := l * Vector3(v.x, 0, v.y)
	var qu := l * Vector3(-v.y, 0, v.x)
	var hoch := 0.0
	var tief := 0.0
	var erst := 0.0
	var erst_a := INF
	var mauer_a := INF
	var steht: float = maxf(m.knoechel(0, -1).y, m.knoechel(0, 1).y) - float(m.u("fuss_hoehe"))      # where he stands in front
	var unter := 0.0
	var nah := 0.0                                         # … and anywhere under or beside him
	var weit := 0.72 if absf(v.x) > 0.5 else 0.62
	for z in [-0.16, 0.0, 0.16]:
		var alt := INF
		for k in range(-9, 19):
			var a := k * 0.04
			if a > weit:
				break
			var p: Vector3 = bx.origin + fw * a + qu * float(z)
			var h := _ground_at(p, bx.origin.y + (0.04 if a < 0.3 else 0.30), bx.origin.y - 0.9)
			if alt != INF:
				var sp: float = h - alt
				if erst < 0.0 and sp >= 0.07 and a > erst_a and a < erst_a + 0.36:      # down and soon up again: a ditch, he steps over it
					erst = 0.0
				if a > 0.30 and absf(sp) >= 0.07 and a < erst_a:
					erst_a = a
					erst = sp
				if a <= 0.30:
					unter = maxf(unter, absf(sp))
				if sp > KLETTERN.STUFE_MAX and h - steht > KLETTERN.STUFE_MAX and a > 0.12:      # (not the far side of a gap)
					mauer_a = minf(mauer_a, a)
				if a > 0.12:
					hoch = maxf(hoch, sp)
					tief = minf(tief, sp)
				nah = maxf(nah, absf(sp))
			alt = h
	# a wall higher than the look from above: straight ahead at the height of the body
	for z in [-0.15, 0.15]:
		var o: Vector3 = bx.origin + qu * float(z)
		var hit: Dictionary = m.strahl(o, o + fw * 0.9)
		if not hit.is_empty() and (hit["normal"] as Vector3).y < 0.3:
			mauer_a = minf(mauer_a, o.distance_to(hit["position"]))
	mauer = mauer_a
	stufe_vorn = erst                                      # the first one counts (a pipe goes up AND down again)
	unter_mir = unter
	if hoch > KLETTER_AB or tief < -KLETTER_AB or mauer < 0.62:
		if spur and not klettert:
			print("spur klettert: hoch %.2f tief %.2f mauer %.2f bei %.2v" % [hoch, tief, mauer, bx.origin])
		klettert = _decke_t <= 0.0
		_kletter_t = 5.0                                      # (while shifting his weight back he may lose sight of it)
	elif klettert and nah >= 0.05:
		_kletter_t = 2.0
	elif klettert and _kletter_t > 0.0:
		_kletter_t -= 0.1
	elif klettert and uneben_jetzt() < 0.02:
		klettert = false


func aufgestellt() -> void:
	"""he is put down anew on his feet (R, another lane, back to the cave): forget the back, a climb, a fall"""
	lage = 1.0
	umklappen = 0.0
	_sturz = 0.0
	_seite = 0.0
	mode = ""
	_stoss_aus()
	prog = []
	_weiter = false
	knie_je = {}
	breit = {}
	nach = {}
	kante = {}
	fuss_z = {}
	wiegen = 0.0
	_amp = 0.0
	_hh = hoehe
	kurs_da = false
	klettert = false
	stufe_vorn = 0.0
	mauer = INF
	_decke_t = 0.0
	kl.an = false
	kl.grund = ""
	if arm.art == "mulde":
		arm.art = "auto"


func verschoben(d: Vector3) -> void:
	"""all bodies were moved by d (the push in the valley, hoehle_roboter.gd): the anchored places go with them"""
	if kl.an:
		kl.verschoben(d)


func rechnet_echt() -> bool:
	"""climbing, changing knees, turning over, getting up: only at his own speed (no push in the valley)"""
	return klettert or kl.an or umklappen > 0.0 or mode in ["prog", "umdrehen", "ablauf", "sprung"]


func hinweis(T) -> String:
	"""why he stops in front of an obstacle ("" = all well)"""
	return kl.grund_text(T) if kl.an else ""


func uneben_jetzt() -> float:
	"""m: how far the four feet are from one plane (0 on a slope, too)"""
	return absf(m.knoechel(0, -1).y - m.knoechel(0, 1).y - m.knoechel(1, -1).y + m.knoechel(1, 1).y) * 0.5


func _fuesse_eben() -> bool:
	var lo := INF
	var hi := -INF
	for i in range(2):
		for s in [-1, 1]:
			var y: float = m.knoechel(i, s).y
			lo = minf(lo, y)
			hi = maxf(hi, y)
	return hi - lo < 0.035


func _knie_passend() -> bool:
	"""changes the knees when the obstacle ahead asks for it; true = he is busy with that now"""
	if mauer < 0.8 or absf(stufe_vorn) < 0.07 or unter_mir > 0.05 or _vor_richt == 0.0 or not _fuesse_eben() or cmd == Vector3.ZERO:
		return false
	var soll := signf(stufe_vorn) * _vor_richt * lage
	for i in range(2):
		if signf(float(knie[i])) != soll:
			_weiter = true
			knie_umschalten(i)
			seq_name = "knie_vorne" if i == 0 else "knie_hinten"
			return true
	return false


func _klettern_step(dt: float) -> void:
	kl.m = m
	if not kl.an:
		kl.start()
	gang_now = "klettern"
	side = move_toward(side, cmd.x, dt * 3.0)
	drive = move_toward(drive, cmd.y, dt * 3.0)
	turn = move_toward(turn, cmd.z, dt * 3.0)
	_hh = clampf(kl.c.y - _ground_at(kl.c, kl.c.y, kl.c.y - hoehe), HOEHE_KRABBELN, 0.46)
	breit = {}
	wiegen = 0.0
	_amp = 0.0
	arm.flach = false
	kl.step(dt, Vector2(drive, -side), turn)


func _setze_gang(d: Dictionary, i: int, s: int, a: Vector3) -> void:
	var w := bein_ik(i, s, a)
	var id := bein(i, s)
	d["hp" + id] = w[0]
	d["hy" + id] = w[1]
	d["kn" + id] = w[2]


# ---- Umfallen: die Beine klappen durch ---------------------------------------------------------------------------------------------
func _lage_pruefen(dt: float) -> void:
	var y: Vector3 = m.body_xf().basis.y
	var up := y.y
	# a fall threatens: where the top of the body will point in a quarter of a second -> the camera arm goes into its trough
	_dreh = _dreh.lerp(m.torso_drehung(), clampf(dt * 25.0, 0.0, 1.0))      # (a foot that touches down makes one hard tick: not a fall)
	var bald: float = (y + _dreh.cross(y) * 0.25).normalized().y * lage
	if umklappen <= 0.0 and bald < 0.70 and arm.art == "auto":
		arm.art = "mulde"
		_sturz = 1.5
	elif _sturz > 0.0:
		_sturz -= dt
		if _sturz <= 0.0 and arm.art == "mulde" and umklappen <= 0.0:
			if up * lage > 0.80:
				arm.art = "auto"
			else:
				_sturz = 0.3
	_seite = _seite + dt if absf(up) < 0.6 and mode != "umdrehen" and m.torso_drehung().length() < 1.0 else 0.0
	if _seite > 1.2:                                         # lies on its side and nothing moves: legs into the lying position, tips over
		_seite = -3.0
		umklappen = 0.001
		_uk_von = m.targets()
		return
	if up * lage < -0.5 and (umklappen <= 0.0 or umklappen < 1.05):
		umgefallen += 1
		umklappen = 0.001
		_uk_von = m.targets()
		lage = -lage
		knie_je = {}
		if mode in ["prog", "umdrehen", "ablauf", "sprung"]:
			_stoss_aus()
			mode = ""


var _uk_von := {}
var _sturz := 0.0                      # > 0: the arm is in the trough because of a (threatening) fall


func _umklappen_step(dt: float) -> void:
	"""0 … 0.8 s: the legs swing through beside the body (they are in the air now) into the lying position; then stand up"""
	umklappen += dt
	if umklappen > 1.0 and umklappen < 1.05 and m.body_xf().basis.y.y * lage < 0.85:      # still tipping: do not stand up yet
		umklappen = 1.01
	arm.art = "mulde"
	for k in fuss_z:
		fuss_z[k]["schwingt"] = umklappen < 0.9
	if umklappen < 1.0:
		var z := pose("liegen")
		var d := {}
		for k in z:
			if str(k).substr(0, 2) in ["hp", "hy", "kn"]:
				var hinten := str(k).substr(2, 1) == "1"      # front legs first, then the rear ones: they do not meet
				d[k] = lerpf(float(_uk_von.get(k, 0.0)), float(z[k]), smoothstep(0.25, 1.0, umklappen) if hinten else smoothstep(0.0, 0.65, umklappen))
		apply(d)
	else:
		var e := smoothstep(1.0, 2.2, umklappen)
		var h0: float = float(m.u("halbe_hoehe")) + 0.004
		var d := {}
		for i in range(2):
			for s in [-1, 1]:
				var aus := -float(knie[i]) * lage
				_setze_gang(d, i, s, Vector3(m.leg_x(i) + aus * 0.20 * (1.0 - e), lage * (float(m.u("fuss_hoehe")) - lerpf(h0, hoehe, e)), s * stand_z(0.03 * (1.0 - e))))
		apply(d)
		if umklappen > 2.4:
			umklappen = 0.0
			breit = {}
			_hh = hoehe
			kurs_da = false
			arm.art = "auto"
			wiegen = 0.0                                    # (the gait begins anew: first sway, then lift)
			_amp = 0.0
			drive = 0.0
			side = 0.0
			turn = 0.0
			if mode != "gang":
				mode = ""
