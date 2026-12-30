extends RefCounted
## Roboter-Labor «Vierbeiner Pro»: der Sprung im Power-Mode (Nr. sim-67, 29.12.2026). Er duckt sich, stösst sich mit allen vier Beinen
## ab, zieht sie in der Luft an, streckt sie vor dem Boden wieder aus und federt die Landung mit den Knien ab.
## Echt gerechnet: es wirken nur die Antriebe (Power-Mode, beim Absprung für einen Augenblick STOSS-mal so schnell), keine
## unsichtbare Kraft. Mit Fahrbefehl springt er nach vorne, ohne fast senkrecht hoch. Masse wie überall in den Steuerungen: die
## des kleinen Roboters (roboter_masse.gd).

# Werte für den Sprung nach vorne: gesucht in der echten Physik (29.12.2026): es zählt der schlechteste von 6 leicht gestörten Sprüngen; hoch: eigene Werte
var STOSS := 3.0                       # × Tempo der Antriebe beim Abstossen
var KRAFT := 1.05                      # × Kraft
var DUCK_H := 0.13                    # m: Körpermitte beim Ducken
var DUCK_X := 0.057                      # m: Füsse beim Ducken vor (+) oder hinter (−) dem Körper
var STRECK := 0.43                     # m: Bein beim Abstossen
var SCHRAEG := 0.719                   # rad: so schräg stösst er sich ab
var NICK := 0.4                       # rad: Nase hoch beim Abstossen
var KP := 1.441                         # hält ihn beim Abstossen waagrecht: gegen die Neigung …
var KD := 0.0                          # … und gegen das Drehen
var VORN := 0.043                      # m: so viel weniger strecken sich die vorderen (in Sprungrichtung) …
var HINTEN := 0.008                    # … und die hinteren Beine
var HOCH := {"stoss": 2.0, "kraft": 1.0, "duck": 0.17, "kp": 1.4, "kd": 0.03}      # senkrecht hoch: rund 0.5 m, höher kippt er in der Luft
var ZUG := 0.24                        # m: so nahe zieht er die Beine in der Luft an
# Auto-Power (Nr. sim-68), je Grösse ein Satz, was fehlt, gilt wie oben; ab = m von der Körpermitte bis zur Kante beim Absprung.
# Über eine Mauer mit enger angezogenen Beinen; Zufallssuche mit rund 230 Sätzen, 30.12.2026, der schlechteste Sprung zählt
const AUF := {1: {"ab": 0.46}, 2: {"ab": 0.42, "KRAFT": 1.166}, 4: {"ab": 0.46, "KRAFT": 1.1}}
const NIEDRIG := {1: 0.14, 2: 0.13, 4: 0.24}      # m: tiefere Hindernisse nimmt er mit dem Satz AUF
const UEBER := {
	1: {"ab": 0.40, "STOSS": 3.389, "KRAFT": 0.964, "SCHRAEG": 0.746, "NICK": 0.545, "ZUG": 0.191, "KP": 0.973, "VORN": 0.044, "LANDE_H": 0.319},
	2: {"ab": 0.41, "STOSS": 3.378, "KRAFT": 1.349, "SCHRAEG": 0.726, "NICK": 0.425, "ZUG": 0.224, "KP": 1.051, "VORN": 0.033, "LANDE_H": 0.320},
	4: {"ab": 0.37, "STOSS": 3.174, "KRAFT": 1.085, "SCHRAEG": 0.743, "NICK": 0.503, "ZUG": 0.226, "KP": 0.990, "VORN": 0.049, "LANDE_H": 0.291}}
var LANDE_H := 0.333                    # m: so weit sind die Beine beim Aufsetzen ausgestreckt …
var FEDER_H := 0.27                    # … und so tief federt er ein
var VORAUS := 0.005                     # s: so weit setzt er die Füsse beim Landen voraus
var FEDER_T := 0.163                    # s

var b                                  # roboter_pro_bewegung.gd
var teil := ""                         # duck | stoss | luft | feder | auf
var t := 0.0
var vor := 0.0                         # −1 zurück, 0 hoch, 1 nach vorne
var weiter := false                    # afterwards he goes on walking
var hoch := 0.0                        # m: how high the body came above its standing height (tests, display)
var weit := 0.0                        # m: from the take-off to the landing
var aufprall := 0.0                    # m/s: how fast he came down
var luft_t := 0.0                      # s in the air
var _h0 := 0.0
var _y0 := 0.0
var _x0 := Vector3.ZERO
var _fz := 0.0
var _dreh := 0.0
var _alt := {}                         # die eigenen Werte, solange ein anderer Satz gilt


func _duck() -> float:
	return DUCK_H if vor != 0.0 else float(HOCH["duck"])


func nimm(satz: Dictionary) -> void:
	"""für den nächsten Sprung diese Werte; zurueck() stellt die eigenen wieder her"""
	zurueck()
	for k in satz:
		if k == "ab":
			continue
		_alt[k] = get(k)
		set(k, satz[k])


func satz_fuer(art: String, hindernis: Dictionary) -> Dictionary:
	var gr := int(round(float(b.m.w.g))) if "w" in b.m else 1
	return UEBER[gr] if art == "drueber" and float(hindernis.get("hoehe", 1.0)) > NIEDRIG[gr] else AUF[gr]


func zurueck() -> void:
	for k in _alt:
		set(k, _alt[k])
	_alt = {}


func in_luft() -> bool:
	return teil in ["stoss", "luft", "feder"]


func start() -> void:
	weiter = b.mode == "gang"
	var w: float = b.cmd.y if absf(b.cmd.y) > 0.1 else b.drive
	vor = signf(w) if absf(w) > 0.3 else 0.0             # (nach vorne, zurück oder hoch: jedes hat seine erprobten Werte)
	b.mode = "sprung"
	b.seq_name = "sprung"
	b.arm.art = "mulde"
	b._sturz = 6.0
	b.kl.an = false
	b.klettert = false
	teil = "duck"
	t = 0.0
	hoch = 0.0
	weit = 0.0
	aufprall = 0.0
	luft_t = 0.0
	var bx: Transform3D = b.m.body_xf()
	_h0 = clampf(bx.origin.y - b._ground_at(bx.origin, bx.origin.y, bx.origin.y - b.hoehe), 0.12, 0.46)
	_fz = b.stand_z()


func _kontakte() -> int:
	var k := 0
	for i in range(2):
		for s in [-1, 1]:
			if b.m.foot_contact(i, s):
				k += 1
	return k


func _beine(h: float, dx: float, schwebt: bool, nick := 0.0, vorn := 0.0, hinten := 0.0) -> void:
	"""all four feet h below the body and dx ahead of the hips; standing legs push the body level"""
	var d := {}
	var bx: Transform3D = b.m.body_xf()
	var fx := bx.basis.x
	fx.y = 0.0
	fx = fx.normalized() if fx.length() > 0.1 else Vector3.RIGHT
	var lvl := Basis(fx, Vector3.UP, fx.cross(Vector3.UP))
	var ist := lvl.inverse() * bx.basis.orthonormalized()
	var fh: float = b.m.u("fuss_hoehe")
	for i in range(2):
		for s in [-1, 1]:
			var rel := Vector3(b.m.leg_x(i) + dx, fh - h + (vorn if i == 0 else hinten), s * _fz)
			b._setze_gang(d, i, s, (ist if schwebt else Basis(Vector3.BACK, nick)).inverse() * rel)
			var id: String = b.bein(i, s)
			if b.fuss_z.has(id):
				b.fuss_z[id]["schwingt"] = schwebt
	b.apply(d)


func _neu(x: String) -> void:
	teil = x
	t = 0.0


func step(dt: float) -> void:
	t += dt
	var m = b.m
	var c: Vector3 = m.body_xf().origin
	var v: Vector3 = m.torso_tempo()
	match teil:
		"duck":
			var e := smoothstep(0.0, 0.55, t)
			_beine(lerpf(_h0, _duck(), e), DUCK_X * vor * e, false)
			if t > 0.75:
				_y0 = c.y - _duck()
				_x0 = c
				m.stoss = STOSS if vor != 0.0 else float(HOCH["stoss"])
				m.stoss_kraft = (KRAFT * 0.9 if "w" in m and float(m.w.g) == 2.0 else KRAFT) if vor != 0.0 else float(HOCH["kraft"])
				_neu("stoss")
		"stoss":
			var w := SCHRAEG * vor
			var kp: float = KP if vor != 0.0 else float(HOCH["kp"])
			var kd: float = KD if vor != 0.0 else float(HOCH["kd"])
			var nick: float = NICK * vor - kp * m.body_xf().basis.x.y - kd * float((m.torso_drehung() as Vector3).dot(m.body_xf().basis.z))
			_beine(STRECK * cos(w), -STRECK * sin(w), false, nick, VORN if vor > 0.0 else (HINTEN if vor < 0.0 else 0.0), HINTEN if vor > 0.0 else (VORN if vor < 0.0 else 0.0))
			if t > 0.06 and (_kontakte() == 0 or t > 0.40):
				_neu("luft")
		"luft":
			luft_t += dt
			hoch = maxf(hoch, c.y - _y0 - b.hoehe)
			var g: float = b._ground_at(c, c.y, c.y - 1.0)
			var bald := v.y < 0.0 and c.y - g + v.y * 0.16 < LANDE_H + 0.02      # soon down: legs out, a little ahead
			if bald:
				_dreh = 1.0
			if _dreh > 0.0:
				var fw: Vector3 = m.body_xf().basis.x
				_beine(LANDE_H, clampf((v.x * fw.x + v.z * fw.z) * VORAUS, -0.16, 0.16), true)
			else:
				_beine(ZUG, 0.0, true)
			if (t > 0.10 and _dreh > 0.0 and _kontakte() >= 1) or t > 3.0:
				_dreh = 0.0
				aufprall = -v.y
				weit = Vector2(c.x - _x0.x, c.z - _x0.z).length()
				m.stoss = 1.0
				m.stoss_kraft = 1.0
				_neu("feder")
		"feder":
			var e2 := 1.0 - pow(1.0 - clampf(t / FEDER_T, 0.0, 1.0), 2.0)      # quick at first, then slower: as the body comes down
			_beine(lerpf(LANDE_H, FEDER_H, e2), 0.04 * vor, false)
			if t > FEDER_T + 0.12:
				_neu("auf")
		"auf":
			_beine(lerpf(FEDER_H, b.hoehe, smoothstep(0.0, 0.8, t)), 0.04 * vor * (1.0 - smoothstep(0.0, 0.8, t)), false)
			if t > 0.95:
				teil = ""
				b.mode = ""
				b.seq_name = ""
				b.arm.art = "auto"
				b._sturz = 0.0
				b.breit = {}
				b._hh = b.hoehe
				b.kurs_da = false
				if weiter and b.cmd != Vector3.ZERO:
					b.start_gang(b.gang)
				else:
					b.apply(b.pose("stehen"))
