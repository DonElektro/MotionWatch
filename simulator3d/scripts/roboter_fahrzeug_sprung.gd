extends RefCounted
## Roboter-Labor, Quad und Mover: Turbo und Sprung im Power-Mode (Nr. sim-68, 30.12.2026).
##   Turbo: DAUER s lang ein höheres Höchsttempo (roboter_fahrzeug_modell.gd turbo_v), die Räder ziehen nur, was der Boden hält. Die Kurve wird
##          dabei so weit aufgemacht, dass er nicht kippt (quer_max()). Danach geht er von selbst aus und lädt PAUSE s nach.
##   Sprung: die Federbeine als Antrieb. duck (sie ziehen sich zusammen) → stoss (sie fahren ruckartig aus) → luft (Räder hochziehen) →
##          lande (wieder ausfahren, stark gedämpft) → fertig. Eine Kraft wirkt nur dort, wo ein Rad auf dem Boden steht, und nur, solange
##          das Bein noch ausfährt: es gibt keine unsichtbare Kraft auf den Wagen. Mit Tempo springt er nach vorne, im Stand hoch.
## Alle Längen, Tempi und Zeiten in den Massen des kleinen Fahrzeugs (1 ×). m = roboter_fahrzeug_modell.gd.

const DAUER := 1.5                     # s Turbo
const PAUSE := 2.0                     # s, bis er wieder geht
const TURBO := 1.8                     # × Höchsttempo im Power-Mode
const QUER := 0.55                     # so viel der Kippgrenze nützt die Kurve im Turbo höchstens …
const QUER_MAX := 6.0                  # … und nie mehr als dies (m/s²): darüber rutscht er nur
# je Art: hub = Absprungtempo (m/s nach oben), v = Tempo beim Anlauf (m/s), an = m Anlauf davor, brems = Dämpfer bei der Landung ×;
# so weit vor der Kante hebt seine Mitte ab: hinauf, drueber, weit (m)
const WERTE := {
	"q4": {"hub": 3.6, "v": 4.0, "an": 2.2, "brems": 3.0, "hinauf": 1.4, "drueber": 1.4, "weit": 0.75},
	"mover": {"hub": 3.6, "v": 4.0, "an": 2.2, "brems": 3.0, "hinauf": 1.4, "drueber": 1.4, "weit": 0.75}}
# für Auto-Power, in m bei 1 ×: gemessen am 30.12.2026, 6 von 6 leicht gestörten Läufen bei 1 ×, 2 × und 4 ×, dazu etwas Reserve
const KOENNEN := {
	"q4": {"hinauf": 0.48, "drueber": 0.42, "drueber_tiefe": 0.40, "weit": 1.5},
	"mover": {"hinauf": 0.45, "drueber": 0.40, "drueber_tiefe": 0.40, "weit": 1.5}}
const DUCK_T := 0.25                   # s: so lange duckt er sich
const DUCK := 0.88                     # so weit zusammen (Anteil des Federwegs)
const EINZUG := 0.8                    # in der Luft: Räder so weit hochgezogen (Anteil des Federwegs)
const BEIN_V := 1.2                    # m/s: so schnell zieht ein Bein sein Rad hoch oder fährt es aus
const V_VOR := 0.4                     # m/s: ab diesem Tempo springt er nach vorne
const FORM := ["rad_d", "spur", "radstand", "federweg", "mast", "masse", "masse_kopf", "masse_rad", "sp_hoehe", "sp_vor", "haftung", "allrad", "moment", "leistung"]

var m
var probe := {}                        # (Messung: andere Werte)
var turbo_t := 0.0                     # s, noch so lange
var pause_t := 0.0
var teil := ""                         # anlauf | duck | stoss | luft | lande
var t := 0.0
var v_soll := 0.0                      # m/s, dieses Tempo hält er bis zur Landung
var hoch := 0.0                        # m: so viel höher als im Stand (Rumpfmitte), Tests und Anzeige
var weit := 0.0                        # m: vom Absprung bis zur Landung
var luft_t := 0.0                      # s ohne Boden
var abgebrochen := false               # der Anlauf war zu langsam
var _p0 := Vector3.ZERO                # Start des Anlaufs …
var _r0 := Vector3.ZERO                # … und seine Richtung
var _weg := 0.0                        # m bis zum Ducken
var _y0 := 0.0
var _ab := Vector3.ZERO
var _letzter := false                  # letzter Schritt beim Abstossen
var _v_ende := 0.0


func w() -> Dictionary:
	return WERTE[m.art] if probe.is_empty() else (WERTE[m.art] as Dictionary).merged(probe, true)


func gibt_es() -> bool:
	return m != null and WERTE.has(m.art)


# ---- Turbo ------------------------------------------------------------------------------------------------------------------
func turbo() -> bool:
	if not gibt_es() or not m.power or teil != "" or turbo_t > 0.0 or pause_t > 0.0 or m.gekippt or m.hold:
		return false
	turbo_t = DAUER
	return true


func turbo_aus() -> void:
	if turbo_t > 0.0:
		_turbo_ende()


func _turbo_ende() -> void:
	turbo_t = 0.0
	pause_t = PAUSE
	m.turbo_v = 0.0


func quer_max() -> float:
	"""m/s² quer, die er im Turbo verträgt, ohne zu kippen (aus Spur und Höhe des Schwerpunkts)"""
	return minf(QUER_MAX, QUER * 9.81 * float(m.bp["spur"]) * 0.5 / maxf(m.com_lokal.y + m.h_mitte, 0.05))


func zaehmen(b: Vector3) -> Vector3:
	"""der Fahrbefehl im Turbo: gleiche Richtung, die Kurve nur so eng, wie er sie bei diesem Tempo fahren kann"""
	var v := maxf(absf(m.tempo), 0.5)
	return Vector3(b.x, b.y, clampf(b.z, -quer_max() / v, quer_max() / v))


# ---- Sprung -----------------------------------------------------------------------------------------------------------------
func laeuft() -> bool:
	return teil != ""


func springen() -> bool:
	"""von Hand: aus der Fahrt nach vorne, im Stand hoch"""
	if not _bereit():
		return false
	v_soll = m.tempo if absf(m.tempo) > V_VOR else 0.0
	_teil("duck")
	return true


func anlaufen(strecke: float) -> bool:
	"""Anlauf aus dem Stand, nach «strecke» m springt er ab"""
	if not _bereit():
		return false
	v_soll = float(w()["v"])
	_weg = strecke - v_soll * DUCK_T
	_p0 = m.body_xf().origin / float(m.g)
	_r0 = m.body_xf().basis.x
	_r0.y = 0.0
	_r0 = _r0.normalized()
	_teil("anlauf")
	return true


func _bereit() -> bool:
	return gibt_es() and m.power and teil == "" and not m.gekippt and not m.hold and m.kontakte * 2 >= m.raeder.size()


func abbrechen() -> void:
	"""vor dem Absprung: anhalten; in der Luft landet er noch"""
	if teil in ["anlauf", "duck"]:
		_ende()


func _teil(n: String) -> void:
	teil = n
	t = 0.0
	if n in ["anlauf", "duck"]:
		abgebrochen = false
		hoch = 0.0
		weit = 0.0
		luft_t = 0.0
	if n == "duck":
		_y0 = m.body_xf().origin.y / float(m.g)


func _ende() -> void:
	teil = ""
	m.turbo_v = 0.0
	m.bein_ruhe()


func step(dt: float) -> void:
	"""vor dem Schritt des Modells (dt schon in der Zeit des kleinen Fahrzeugs)"""
	pause_t = maxf(0.0, pause_t - dt)
	if turbo_t > 0.0:
		turbo_t -= dt
		if turbo_t <= 0.0 or not m.power or m.gekippt:
			_turbo_ende()
		else:
			m.turbo_v = float(m.p["tempo_max"]) * m.POWER_FLOTT * TURBO
	if teil == "":
		return
	t += dt
	var x: Transform3D = m.body_xf()
	var p := x.origin / float(m.g)
	var fw := float(m.bp["federweg"])
	if v_soll != 0.0:
		m.turbo_v = maxf(absf(v_soll), m.turbo_v)
	match teil:
		"anlauf":
			var s := (p - _p0).dot(_r0)
			if s >= _weg:
				if m.tempo < v_soll * 0.88:                    # (zu glatt: lieber stehen bleiben)
					abgebrochen = true
					_ende()
				else:
					v_soll = m.tempo
					_teil("duck")
			elif t > 4.0 or not m.power:
				abgebrochen = true
				_ende()
		"duck":
			if not m.power:
				_ende()
				return
			m.bein_tiefer = (DUCK - m.RUHE_ANTEIL) * fw * clampf(t / (DUCK_T * 0.5), 0.0, 1.0)
			if t >= DUCK_T:
				m.bein_tiefer = 0.0
				_ab = p
				_teil("stoss")
				_letzter = false
				_stossen(dt)
		"stoss":
			if m.kontakte == 0 or t > 0.25 or not _stossen(dt):
				m.bein_kraft = []
				m.bein_tiefer = fw                             # (die Federn sind gleich entspannt)
				_teil("luft")
		"luft", "lande":
			luft_t += dt if m.kontakte == 0 else 0.0
			hoch = maxf(hoch, p.y - _y0)
			var v: Vector3 = m._v()
			if teil == "luft":
				m.bein_aus = move_toward(m.bein_aus, -EINZUG * fw, BEIN_V * dt)
				if t > 0.05:
					m.bein_tiefer = 0.0
				if v.y < 0.0 and _boden(p) < maxf(0.02, -v.y * (EINZUG * fw / BEIN_V + 0.03)):
					_teil("lande")
				elif t > 3.0:
					_teil("lande")
			else:
				m.bein_aus = move_toward(m.bein_aus, 0.0, BEIN_V * dt)
				m.bein_brems = float(w()["brems"])
				if m.kontakte > 0 and weit == 0.0:
					weit = Vector2(p.x - _ab.x, p.z - _ab.z).length()
					t = 0.0
				if (weit > 0.0 and t > 0.35) or t > 2.0:
					_ende()


func _boden(p: Vector3) -> float:
	"""m, die unter den ausgefahrenen Rädern noch frei sind (Sensor in der Mitte)"""
	var tief: float = m.h_mitte + float(m.bp["federweg"]) * m.RUHE_ANTEIL
	var h: Dictionary = m.strahl(p * float(m.g), (p - Vector3(0, tief + 2.0, 0)) * float(m.g))
	return (p.y - (h["position"] as Vector3).y / float(m.g)) - tief if not h.is_empty() else 9.0


func _stossen(dt: float) -> bool:
	"""Kraft je Bein (N): so viel, dass er am Ende des Federwegs das Tempo «hub» hat; verteilt nach der Radlast, dazu hält sie
	ihn waagrecht (gegen Nicken und Rollen). Alle hören zusammen auf, sobald das erste ausgefahren ist; false = so weit"""
	if _letzter:
		return false
	var fw := float(m.bp["federweg"])
	var hub := float(w()["hub"])
	var a := hub * hub / (2.0 * DUCK * fw)                      # m/s² nach oben, auf dem ganzen Weg gleich
	var rest := 0.0                                            # m, die die Beine im Mittel noch ausfahren …
	var kurz := INF                                            # … und das kürzeste
	for q in m.raeder:
		if q["kontakt"]:
			rest += float(q["comp"]) / float(maxi(1, m.kontakte))
			kurz = minf(kurz, float(q["comp"]))
	var vy: float = (m._v() as Vector3).y
	if t == 0.0:
		_v_ende = sqrt(2.0 * a * rest)
	if kurz - maxf(vy, 0.0) * dt <= (vy + a * dt) * dt:                             # der letzte Schritt: nur noch so viel, wie der Weg an Arbeit hergibt
		_letzter = true
		a = clampf((_v_ende - vy) / dt, 0.0, a * 2.0)
	var last: Array = m.rad_last_ruhe()
	var F: float = m.total_mass * (a + 9.81)
	var summe := 0.0
	for l in last:
		summe += float(l)
	var b: Basis = m.body_xf().basis.orthonormalized()
	var om: Vector3 = m._om()
	var I: Vector3 = m.traegheit()
	var nick := asin(clampf(b.x.y, -1.0, 1.0))
	var roll := asin(clampf(-b.z.y, -1.0, 1.0))                # + = rechts tiefer
	var ln := clampf(-nick / 0.6, -0.6, 0.6)                   # rad/s: bis zur Landung wieder waagrecht
	var lr := clampf(-roll / 0.6, -0.6, 0.6)
	var mn := I.z * (ln - om.dot(b.z)) / 0.03                  # N·m
	var mr := I.x * (lr - om.dot(b.x)) / 0.03
	var sx := 0.0
	var sz := 0.0
	for i in last.size():
		var q: Vector3 = m.rad_ruhe_lokal(i) - m.com_lokal
		sx += q.x * q.x
		sz += q.z * q.z
	var out := []
	for i in last.size():
		var q: Vector3 = m.rad_ruhe_lokal(i) - m.com_lokal
		out.append(clampf(F * float(last[i]) / summe + mn * q.x / sx - mr * q.z / sz, 0.0, F * 0.6))
	m.bein_kraft = out
	return true


# ---- für Auto-Power ----------------------------------------------------------------------------------------------------------
func wie_gebaut() -> bool:
	"""die gemessenen Werte gelten nur für das Fahrzeug ab Werk (± 10 %)"""
	var s: Dictionary = m.start_werte(m.art)
	return FORM.all(func(k): return absf(float(m.p[k]) - float(s[k])) <= maxf(absf(float(s[k])) * 0.1, 0.02))


func koennen() -> Dictionary:
	return (KOENNEN[m.art] as Dictionary) if wie_gebaut() else {}


func abstand(art: String, h: Dictionary) -> float:
	"""m von seiner Mitte bis zur Kante, wo der Anlauf beginnt"""
	return float(w()["an"]) + _ab_kante(art, h)


func _ab_kante(art: String, h: Dictionary) -> float:
	return float(w()[art]) - (float(h.get("tiefe", 0.0)) * 0.5 if art == "drueber" else 0.0)


func start(art: String, h: Dictionary) -> bool:
	return art in ["hinauf", "drueber", "weit"] and anlaufen(abstand(art, h) - _ab_kante(art, h))
