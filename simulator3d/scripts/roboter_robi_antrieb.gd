extends "res://scripts/roboter_klassisch_bewegung.gd"
## Roboter-Labor «Robi» (Nr. robi-1): die Zwischenschicht. Das Labor, die Steuerung und die Höhle sprechen mit ihr wie mit jeder
## anderen «bew» (mode, gang, cmd, tempo, set_goal, start_gang, start_ablauf, stop, step …); innen rechnen
##   roboter_robi_bewegung.gd   Gleichgewicht, Stehen, Gehen, Ausfallschritt (gehen, soll_v, stell_auf, step, umgefallen, phase, grund)
##   roboter_robi_aufstehen.gd  nach einem Sturz aufstehen (start, step, fertig, gescheitert, phase, uebergib)
##   roboter_robi_rennen.gd     rennen, Gangart «Rennen» (Nr. robi-3): läuft an, rennt, bremst, gibt an das Gehen zurück
##   roboter_robi_sprung.gd     Sprung aus dem Stand: «Hochsprung», «Weitsprung», «Über das Hindernis»
##   roboter_robi_kunst.gd      Kunststücke «Rolle vorwärts» und «Salto» (nur im Power-Mode), nur bei normaler Schwerkraft. Er drosselt
##                              dabei die Antriebe: bei jedem Abbruch muss ende() laufen (_ohne_modul). Stopp und Power-Mode umschalten
##                              brechen ab: er lässt sich fallen und steht auf wie nach jedem Sturz
## Können für Auto-Power (Schnittstelle: Kopf von roboter_autopower.gd): koennen…() ganz unten bei den Sprüngen; hilft_sich_selbst()
## Hier selbst: Fahrbefehl -> Soll-Tempo (sanft), Ziel anlaufen, Winken und Umschauen im Stand, Blick des Kopfs, Regler von Hand,
## Stösse zum Ausprobieren (die einzige Kraft von aussen: sie wirft ihn, sie hält ihn nie).
## Neu hingestellt wird er, sobald das Modell place() gezählt hat (roboter_robi_labor.gd gesetzt) - egal wer das war.

const BEWEGUNG = preload("res://scripts/roboter_robi_bewegung.gd")
const AUFSTEHEN = preload("res://scripts/roboter_robi_aufstehen.gd")
const RENNEN = preload("res://scripts/roboter_robi_rennen.gd")
const SPRUNG = preload("res://scripts/roboter_robi_sprung.gd")
const KUNST = preload("res://scripts/roboter_robi_kunst.gd")
const POSEN_R := [["stehen", "Stehen"]]
const GAENGE_R := [["gehen", "Gehen"], ["rennen", "Rennen"]]
const ABLAEUFE_R := [["winken", "Winken"], ["umschauen", "Umschauen"], ["aufstehen", "Aufstehen"],
	["hochsprung", "Hochsprung"], ["weitsprung", "Weitsprung"], ["hindernis", "Über das Hindernis"]]
const SPRUENGE := ["hochsprung", "weitsprung", "hindernis"]
const KUNST_R := [["rolle", "Rolle vorwärts"], ["salto", "Salto"]]     # Salto nur im Power-Mode
const TEMPO := [0.1, 0.8]              # m/s Regler (vorwärts); geprüft ist die Bewegung bis 1.0
const FLOTT_R := 1.25                  # Power-Mode: so viel schneller geht er (gehen, nicht rennen)
const V_MAX := [0.8, 1.0]              # m/s höchstens vorwärts (normal, Power-Mode)
const V_ZURUECK := 0.5
const V_SEITE := 0.35
const ANTEIL_ZURUECK := 0.75           # rückwärts, seitwärts: dieser Anteil des Tempos
const ANTEIL_SEITE := 0.6
const DREHEN := 0.5                    # rad/s bei vollem Befehl
const SANFT := 0.8                     # m/s²
const STOSS_S := 0.1                   # s: so lange wirkt ein Stoss
const TEMPO_R := [0.9, 2.5]            # m/s Regler beim Rennen
const RENN_AN := 0.9                   # m/s: ab diesem Soll rennt er, unter RENNEN.V_AUS geht er wieder
const RENN_DREHEN := 1.0               # rad/s bei vollem Befehl (das Rennen begrenzt es selbst nach Tempo)
const SPERRE_WEIT := 2.0               # m: nach einem Halt vor schlechtem Boden geht er so weit, bevor er wieder rennt
const SPERRE_DREH := 0.5               # rad: … oder er schaut in eine andere Richtung
const HOCH := [0.40, 0.60]             # m: Sohlen beim «Hochsprung» [normal, Power-Mode], so geprüft
const WEIT := [1.00, 1.20]             # m: «Weitsprung»
const NAHE := 0.45                     # m: weiter weg vom Hindernis springt er nicht sinnvoll ab
const HINWEIS_S := 6.0                 # s: so lange steht da, warum er nicht springt
# Können für Auto-Power (immer mit Power, gemessen 30.12.2026)
const KANN := {"weit": 0.55, "drueber": 0.245, "drueber_tiefe": 0.22}   # m: Graben; Hindernis (Höhe, Dicke): dickere streift er manchmal
const KANN_AB := 0.30                  # m: so weit steht die Mitte des Beckens vor der Kante
const NOCH_NICHT := ["steht nicht ruhig", "Füsse stehen nicht nebeneinander", "Zuerst muss er ruhig stehen"]      # das gibt sich: er versucht es nochmals
const SCHWERE := [9.81, 0.15]          # m/s² normal ± : nur so sind die Kunststücke geprüft
const LIEGT_S := 0.6                   # s nach dem Sturz, dann steht er auf
const RUHE_S := 2.5                    # s nach dem Gehen: tritt er danach ohne Befehl, fängt er sich ab

var b = null                           # roboter_robi_bewegung.gd
var arm = Blick.new()                  # der Kopf (heisst wie der Kamera-Arm des Vierbeiners Pro: dieselben Wege für Stick und SpaceMouse)
var selbst_auf := true                 # Schalter «Steht selbst wieder auf»
var springt_selbst := false            # Schalter «Springt selbst über Hindernisse»
var tempo_geh: float:                  # je Gangart ein eigenes Tempo («tempo» ist das der gewählten); so gespeichert
	get: return tempo if _gang_ist == "gehen" else float(_tempi["gehen"])
var tempo_renn: float:
	get: return tempo if _gang_ist == "rennen" else float(_tempi["rennen"])
var stoss_n := 25.0                    # N·s je Stoss-Knopf
var zustand := ""                      # "" (steht oder geht) | rennt | springt | kunst | liegt | steht_auf
var stuerze := 0
var umklappen := 0.0                   # (für roboter_labor.gd _move_text)
var hand := {}                         # Antrieb -> Winkel von Hand (Regler), bis «Stehen» oder «Stopp»
var gehalten := false
var _gang_ist := "gehen"
var _tempi := {"gehen": 0.4, "rennen": 2.0}
var _renn = null                       # roboter_robi_rennen.gd, solange er rennt
var _akt = null                        # der laufende Sprung oder das laufende Kunststück
var _akt_name := ""
var _vor := ""                         # bestellt: sobald er ruhig steht
var _vor_t := 0.0
var _vor_ruhig := 0.0
var _sperre := {}                      # er hat beim Rennen von selbst gebremst: {grund, ort, yaw}
var _auto_t := 0.0                     # s: so lange steht er schon vor einem Hindernis («Springt selbst»)
var _auto_nein := false                # … und hat es dort schon versucht
var _hinweis := ""
var _hinweis_t := 0.0
var _hinweis_satz := false             # … ein ganzer Satz (Kunststücke), ohne «Springt nicht»
var _auftrag := false                  # Auto-Power hat diesen Sprung bestellt (koennen_start)
var _dann_gang := false                # nach dem Sprung geht er weiter
var letzter_sprung := {}               # {art, hoch, weit, hub}: gemessen, zum Anzeigen und Prüfen
var _auf = null                        # der laufende Versuch aufzustehen
var _gescheitert := false
var _gesehen := -1
var _soll := Vector3.ZERO
var _liegt := 0.0
var _ruhe := 99.0
var _stoss := []                       # [Kraft, Rest s]
var _geste := ""
var _geste_t := 0.0
var _geste_k := 0.0                    # 0 … 1 weich hinein und hinaus
var _geste_w := {}


class Blick extends RefCounted:
	## Blick des Kopfs: x = links +, y = hoch + (°). art / fest / hebel: gleiche Namen wie roboter_pro_arm.gd
	var blick := Vector2.ZERO
	var art := "auto"
	var fest := false
	var hebel := "normal"
	var jetzt := Vector2.ZERO

	func hoeher(_grad: float) -> void:
		pass


func _init() -> void:
	tempo = 0.4
	gang = "gehen"
	gang_now = "gehen"


func posen() -> Array:
	return POSEN_R


func gaenge() -> Array:
	return GAENGE_R


func ablaeufe() -> Array:
	return ABLAEUFE_R + KUNST_R


func tempo_bereich() -> Array:
	return TEMPO_R if gang == "rennen" else TEMPO


func gang_abgleichen() -> void:
	"""the gait was changed (also directly from outside): its own speed comes with it"""
	if gang == _gang_ist:
		return
	if not gang in ["gehen", "rennen"]:
		gang = "gehen"
		if _gang_ist == gang:
			return
	_tempi[_gang_ist] = tempo
	_gang_ist = gang
	tempo = float(_tempi[gang])
	_sperre = {}


func gang_werk() -> String:
	return "gehen"


func ring_methods() -> Array:
	return []


func bereit() -> bool:
	return b != null and m != null and m.built_ok and m.gesetzt == _gesehen


func _hingestellt() -> void:
	"""just placed anew and a command comes before the next step: begin first, or that step would forget the command"""
	if m != null and m.built_ok and not m.hold and m.gesetzt != _gesehen:
		aufgestellt()


func im_stand() -> bool:
	return bereit() and zustand == "" and not b.umgefallen and str(b.phase) == "stand"


func laeuft() -> bool:
	return zustand == "rennt" or mode == "gang" and _soll.length() > 0.02


# ---- Befehle -----------------------------------------------------------------------------------------------------------------
func start_gang(g: String) -> void:
	gang = g if g in ["gehen", "rennen"] else "gehen"
	gang_abgleichen()
	gang_now = gang
	if zustand in ["springt", "kunst"] and not _auftrag and mode != "gang":
		_spaeter()                                             # (in the air he cannot walk, and Auto-Power must not plan a way from there)
		return
	mode = "gang"
	seq_name = ""
	_geste = ""
	_nicht_bestellt()


func _spaeter() -> void:
	"""a drive command during a jump or a trick ordered by hand: it holds as soon as he stands again"""
	_dann_gang = true
	mode = "ablauf"
	seq_name = _akt_name


func _nicht_bestellt() -> void:
	"""an ordered jump that has not begun is off (one in the air he finishes)"""
	_vor = ""
	if zustand != "springt":
		_auftrag = false


func stop() -> void:
	_kunst_abbruch()
	_dann_gang = false
	mode = ""
	goal = null
	goal_reached = false
	plan = ""
	cmd = Vector3.ZERO
	seq_name = ""
	_geste = ""
	_nicht_bestellt()
	hand = {}


func set_power(on: bool) -> void:
	var f := FLOTT_R if on else 1.0
	if not is_equal_approx(f, flott):
		_kunst_abbruch()                                       # (its drives are set for the power he began with)
	flott = f


func pose(_name: String) -> Dictionary:
	return m.stand_winkel() if m != null else {}


func apply(d: Dictionary) -> void:
	"""a ready pose: arms, waist and head go there - the legs belong to the balance"""
	hand = {}
	var beine: bool = m.hold
	for k in d:
		if beine or not str(k).left(2) in m.TEILE_BEIN:
			m.set_target(k, float(d[k]))


func von_hand(id: String) -> void:
	"""slider of a drive: it stays there"""
	_hingestellt()
	_geste = ""
	hand[id] = null


func start_ablauf(name: String) -> void:
	_hingestellt()
	if name == "aufstehen":
		if zustand == "liegt":
			_aufstehen()
		return
	var kunst := KUNST_R.any(func(e): return e[0] == name)
	if not (kunst or name in SPRUENGE or name in ["winken", "umschauen"]) or not zustand in ["", "rennt"]:
		return
	if kunst and _kunst_nein(name) != "":                      # (he does not stop for it)
		_sag(_kunst_nein(name), true)
		return
	goal = null
	cmd = Vector3.ZERO
	mode = "ablauf"                                        # (he stops first, then he waves or jumps: _gesten, _bestellt)
	seq_name = name
	_geste = ""
	_nicht_bestellt()
	if kunst or name in SPRUENGE:
		_vor = name
		_vor_t = 0.0
		_vor_ruhig = 0.0
		_hinweis = ""
		return
	_geste = name
	_geste_t = 0.0


func stossen(woher: String, ns := -1.0) -> void:
	"""a push of ns N·s against the trunk; woher: vorne | hinten | links | rechts (the side it comes from, seen from him)"""
	_hingestellt()
	if not bereit():
		return
	var x: Vector3 = m.body_xf().basis.x
	x = Vector3(x.x, 0, x.z).normalized()
	var z := x.cross(Vector3.UP)
	var r: Vector3 = {"vorne": -x, "hinten": x, "links": z, "rechts": -z}.get(woher, Vector3.ZERO)
	_stoss.append([r * clampf(ns if ns >= 0.0 else stoss_n, 0.0, 200.0) / STOSS_S, STOSS_S])


func aufgestellt() -> void:
	"""stands upright at root_xf: everything starts anew"""
	b = BEWEGUNG.new(m)
	m.eigene_lage = true
	b.stell_auf()
	m.eigene_lage = false
	_gesehen = m.gesetzt
	zustand = ""
	_soll = Vector3.ZERO
	_liegt = 0.0
	_ruhe = 99.0
	_stoss = []
	_geste = ""
	_geste_k = 0.0
	hand = {}
	arm.jetzt = Vector2.ZERO
	_ohne_modul()
	_hinweis = ""


func _ohne_modul() -> void:
	"""no running, no jump, no trick (its drives as usual again), nothing ordered"""
	_renn = null
	if _akt != null and _akt.has_method("ende"):
		_akt.ende()
	_akt = null
	_akt_name = ""
	_auf = null                                                # (it lets go of the drives when it disappears: Power-Mode)
	_vor = ""
	_sperre = {}
	_auto_t = 0.0
	_auto_nein = false
	_auftrag = false
	_dann_gang = false


func aufstehen_laeuft() -> bool:
	return zustand == "steht_auf"


# ---- jeden Physik-Schritt ----------------------------------------------------------------------------------------------------
func step(dt: float) -> void:
	if m == null or not m.built_ok or dt <= 0.0:
		return
	gang_abgleichen()
	if m.hold:
		_festhalten()
		return
	if gehalten:                                               # let go: he stands on the ground below
		gehalten = false
		var o: Vector3 = m.body_xf().origin
		var x: Vector3 = m.body_xf().basis.x
		var h: Dictionary = m.strahl(o + Vector3(0, 0.2, 0), o - Vector3(0, 3.0, 0))
		m.root_xf = Transform3D(Basis(Vector3.UP, atan2(-x.z, x.x)), h["position"] if not h.is_empty() else o - Vector3(0, 0.9, 0))
		aufgestellt()
	if b == null or m.gesetzt != _gesehen:
		aufgestellt()
	for id in hand:                                            # what the slider wants now
		hand[id] = float(m.servos[m.servo_index(id)]["target"]) if hand[id] == null else hand[id]
	match zustand:
		"":
			_fahren(dt)
			if zustand == "rennt":                             # (just begun: from this step on roboter_robi_rennen.gd calculates)
				_rennen(dt)
			else:
				b.step(dt)
			if b.umgefallen:
				_gestuerzt()
			else:
				_gesten(dt)
				_bestellt(dt)
				_blicken(dt)
				for id in hand:
					if not str(id).left(2) in m.TEILE_BEIN:
						m.set_target(id, float(hand[id]))
		"rennt":
			_rennen_befehl()
			_rennen(dt)
			if b.umgefallen:
				_gestuerzt()
			else:
				_blicken(dt)
		"springt", "kunst":
			_akt.step(dt)
			if _akt.gescheitert or zustand == "kunst" and not _akt.direkt and not selbst_auf:
				_gestuerzt()
			elif _akt.fertig:
				_gelandet()
		"liegt":
			_liegt += dt
			if selbst_auf and _liegt > LIEGT_S and not _gescheitert:
				_aufstehen()
		"steht_auf":
			_auf.step(dt)
			if _auf.fertig:
				_uebergeben()
			elif _auf.gescheitert:
				_gescheitert = true
				zustand = "liegt"
	_hinweis_t += dt
	gang_now = "rennen" if zustand == "rennt" else "gehen"
	stuetz_fuesse = m.feet_on_ground().size()
	for q in _stoss:
		m.kraft_auf(m.rumpf, q[0] * minf(1.0, float(q[1]) / dt))
		q[1] = float(q[1]) - dt
	_stoss = _stoss.filter(func(q): return float(q[1]) > 1e-6)


func _will() -> Vector3:
	"""the drive command [strafe, forward, turn], from the hand or from the goal"""
	if _auftrag:                                               # (Auto-Power passes the drive command on: he stands until he jumps)
		return Vector3.ZERO
	var want := cmd if mode == "gang" else Vector3.ZERO
	if goal != null and want == Vector3.ZERO and mode == "gang":
		want = _plan_goal()
	return want


func _fahren(dt: float) -> void:
	"""drive command -> speed for the balance: x forward, z to the right (m/s), y turn (rad/s, + left)"""
	var want := _will()
	if gang == "rennen" and _darf_rennen(want) and _renn_v(want) >= RENN_AN:
		_renn = RENNEN.new(m)
		_renn.start(b)
		zustand = "rennt"
		_rennen_befehl()
		return
	var v: float = tempo * flott
	if gang == "rennen" and cmd == Vector3.ZERO:               # (close to the goal: as when walking)
		v = minf(v, float(_tempi["gehen"]) * flott)
	var soll := Vector3(want.y * v * (1.0 if want.y > 0.0 else ANTEIL_ZURUECK), want.z * DREHEN * clampf(v / 0.4, 0.6, 1.2), -want.x * v * ANTEIL_SEITE)
	var vm: float = V_MAX[1 if flott > 1.0 else 0]
	soll = Vector3(clampf(soll.x, -V_ZURUECK, vm), clampf(soll.y, -0.8, 0.8), clampf(soll.z, -V_SEITE, V_SEITE))
	if str(_sperre.get("grund", "")) == "Wand voraus":         # (running: he does not walk on into the wall either)
		soll.x = minf(soll.x, 0.0)
	_soll = Vector3(move_toward(_soll.x, soll.x, SANFT * dt), move_toward(_soll.y, soll.y, 1.5 * dt), move_toward(_soll.z, soll.z, SANFT * dt))
	drive = want.y
	side = want.x
	turn = want.z
	var geht := soll != Vector3.ZERO or _soll.length() > 0.05
	b.gehen = geht
	b.soll_v = _soll if geht else Vector3.ZERO
	_ruhe = 0.0 if geht else _ruhe + dt


# ---- rennen ----------------------------------------------------------------------------------------------------------------------
func _renn_v(want: Vector3) -> float:
	"""m/s he should run for this command; 0 = no running (sideways, back, standing)"""
	if mode != "gang" or want.y <= 0.0 or absf(want.x) > want.y:
		return 0.0
	var v: float = minf(want.y * tempo * flott, TEMPO_R[1])
	if goal != null and cmd == Vector3.ZERO:                   # to a goal: slow enough to stop there and to get round to it
		var to: Vector3 = (goal as Vector3) - m.body_xf().origin
		var weit := Vector2(to.x, to.z).length()
		v = minf(v, sqrt(1.8 * maxf(0.0, weit - 1.2)))
		var x: Vector3 = m.body_xf().basis.x
		var quer := absf(Vector2(x.x, x.z).angle_to(Vector2(to.x, to.z)))
		v = minf(v, sqrt(weit / maxf(2.0 * sin(minf(quer, PI * 0.5)), 0.05)))
	return v


func _darf_rennen(want: Vector3) -> bool:
	"""he braked by himself: only when released, turned away or (not at a wall) some metres further he runs again"""
	if not _sperre.is_empty():
		var weg: Vector3 = m.body_xf().origin - (_sperre["ort"] as Vector3)
		if want.y <= 0.0 or absf(wrapf(b.yaw - float(_sperre["yaw"]), -PI, PI)) > SPERRE_DREH \
				or str(_sperre["grund"]) != "Wand voraus" and Vector2(weg.x, weg.z).length() > SPERRE_WEIT:
			_sperre = {}
	return _sperre.is_empty() and str(b.grund) == ""


func _rennen_befehl() -> void:
	var want := _will()
	var v := _renn_v(want)
	drive = want.y
	side = want.x
	turn = want.z
	if v <= 0.0 or gang != "rennen":
		_renn.halt = true                                      # brakes; ends standing (or walking on: _rennen)
	elif _renn.halt and str(_renn.grund) == "":
		_renn.halt = false                                     # sent on again while he was braking
	_renn.soll_v = Vector3(v, want.z * RENN_DREHEN, 0)
	_soll = _renn.soll_v
	_ruhe = 0.0


func _rennen(dt: float) -> void:
	_renn.step(dt)
	if _renn.gescheitert:
		b.umgefallen = true
	elif _renn.fertig and _renn.uebergib(b):
		var geht: bool = _will().y > 0.0 and mode == "gang"
		zustand = ""
		if str(_renn.grund) != "":
			_sperre = {"grund": str(_renn.grund), "ort": m.body_xf().origin, "yaw": b.yaw}
			geht = geht and str(_renn.grund) != "Wand voraus"
		_soll = Vector3(clampf(b.ist_v.x, 0.0, V_MAX[0]), 0, 0) if geht else Vector3.ZERO      # the walk goes on with the speed he has
		_renn = null


# ---- springen, Kunststücke -------------------------------------------------------------------------------------------------------
func _bestellt(dt: float) -> void:
	"""an ordered jump begins as soon as he stands calmly; «Springt selbst»: also in front of an obstacle he was sent over"""
	if _vor != "":
		_vor_t += dt
		if _vor_ruhig == 0.0 and im_stand() and _geste_k <= 0.0 and _ist_kunst(_vor):
			_haltung()
		_vor_ruhig = _vor_ruhig + dt if im_stand() and _geste_k <= 0.0 else 0.0
		if _vor_ruhig > 0.4:
			var warum := _springe(_vor)
			if warum in NOCH_NICHT and _vor_t < 6.0:
				_vor_ruhig = 0.0
			elif warum != "":
				_nein(warum, _ist_kunst(_vor))
		elif _vor_t > 10.0:
			_nein("steht nicht ruhig")
		return
	if str(b.grund) == "":
		_auto_t = 0.0
		_auto_nein = false
		return
	if not springt_selbst or _auto_nein or not im_stand() or _soll.x < 0.05 or _soll.x < absf(_soll.z):
		_auto_t = 0.0
		return
	_auto_t += dt
	if _auto_t > 0.6:
		var warum := _springe("hindernis")
		if warum in NOCH_NICHT:
			_auto_t = 0.2
		elif warum != "":
			_auto_nein = true
			_sag(warum)


# ---- Können (Auto-Power, Schnittstelle: Kopf von roboter_autopower.gd; alles in den Massen des kleinen Robi) --------------------------
func hilft_sich_selbst() -> bool:
	"""true: Auto-Power lenkt ihn nicht um. Nur wenn der Schalter «Springt selbst über Hindernisse» an ist, sonst gilt Auto-Power unverändert"""
	return springt_selbst


func koennen() -> Dictionary:
	return KANN


func koennen_abstand(_art: String, _hindernis: Dictionary) -> float:
	return KANN_AB


func koennen_start(art: String, _hindernis: Dictionary) -> bool:
	"""he measures the obstacle again himself (roboter_robi_sprung.gd miss) and jumps as soon as he stands calmly"""
	if not art in ["weit", "drueber"] or not bereit() or zustand != "":
		return false
	_vor = "hindernis"
	_vor_t = 0.0
	_vor_ruhig = 0.0
	_hinweis = ""
	_auftrag = true
	return true


func koennen_laeuft() -> bool:
	return _auftrag


func koennen_bereit() -> bool:
	"""false: he lies or gets up (by himself)"""
	return bereit() and zustand == ""


func _ist_kunst(name: String) -> bool:
	return KUNST_R.any(func(e): return e[0] == name)


func _kunst_nein(name: String) -> String:
	"""why this trick is not possible now, whatever he does; "" = possible"""
	if absf(m.schwere() - SCHWERE[0]) > SCHWERE[1]:
		return "Kunststücke gehen nur bei normaler Schwerkraft"
	return "Der Salto geht nur im Power-Mode" if name == "salto" and not m.power else ""


func _haltung() -> void:
	"""before a trick: arms, waist and head straight, whatever the sliders did"""
	hand = {}
	arm.blick = Vector2.ZERO
	var d: Dictionary = m.stand_winkel()
	for id in d:
		if not str(id).left(2) in m.TEILE_BEIN:
			m.set_target(id, float(d[id]))


func _kunst_abbruch() -> void:
	"""broken off in the middle: he lets himself fall and gets up as after every fall"""
	if zustand == "kunst":
		_gestuerzt()


func _nein(warum: String, satz := false) -> void:
	_vor = ""
	_auftrag = false
	_sag(warum, satz)
	if mode == "ablauf":
		mode = ""
		seq_name = ""


func _sag(warum: String, satz := false) -> void:
	_hinweis = warum
	_hinweis_satz = satz
	_hinweis_t = 0.0


func _springe(name: String) -> String:
	"""begins the jump (or the trick) now; "" = he jumps, else why not"""
	var p := 1 if m.power else 0
	var a = null
	if name in SPRUENGE:
		a = SPRUNG.new(m)
		var w := 0.0
		var h: float = HOCH[p]
		if name != "hochsprung":
			var o: Vector3 = (a.sohle(-1) + a.sohle(1)) * 0.5
			var x: Vector3 = m.frame_of(m.becken).basis.x
			var wand: float = RENNEN.new(m).wand(o, Vector3(x.x, 0, x.z).normalized(), Vector3.UP, SPRUNG.SICHT)
			var r: Dictionary = a.miss()
			w = WEIT[p]
			h = 0.15
			if r["art"] == "frei":
				if name == "hindernis":
					return "kein Hindernis voraus" if wand == INF else "Wand voraus"
			elif name == "hindernis" or float(r["ab"]) < w + 0.3:      # (a long jump ends before it if it is far enough away)
				if str(r["grund"]).begins_with("zu hoch"):
					return r["grund"]
				if str(r["grund"]) != "":
					if wand < INF:
						return "Wand voraus"
					return "zu weit weg, zuerst näher heran" if float(r["ab"]) > NAHE and str(r["grund"]).begins_with("zu weit (") else str(r["grund"])
				w = r["weite"]
				h = r["hoehe"]
			if wand < w + 0.45:
				return "Wand voraus"
		var c: Vector3 = m.com()
		if not m.strahl(c, c + Vector3(0, 1.0 + h, 0)).is_empty():
			return "zu wenig Platz über dem Kopf"
		if not a.start(w, h):
			return a.grund
	else:
		if _kunst_nein(name) != "":                            # (the Power-Mode was switched off in between)
			return _kunst_nein(name)
		a = KUNST.new(m)
		if not a.start(name):
			return a.grund
	b.gehen = false
	b.soll_v = Vector3.ZERO
	_akt = a
	_akt_name = name
	_vor = ""
	_hinweis = ""
	_soll = Vector3.ZERO
	_sperre = {}
	_auto_t = 0.0
	zustand = "springt" if name in SPRUENGE else "kunst"
	return ""


func _gelandet() -> void:
	if not _akt.uebergib(b):                               # (not steady yet: he goes on with step())
		return
	if zustand == "springt":
		letzter_sprung = {"art": _akt_name, "hoch": _akt.hoch, "weit": _akt.weit, "hub": _akt.hub}
	elif not _akt.direkt:                                  # (he fell and got up again)
		stuerze += 1
	zustand = ""
	_akt = null
	_auftrag = false
	_soll = Vector3.ZERO
	_ruhe = 99.0
	if mode == "ablauf":
		mode = "gang" if _dann_gang else ""
		seq_name = ""
	_dann_gang = false


func _plan_goal() -> Vector3:
	"""[strafe, forward, turn] to the goal; behind him he turns on the spot first"""
	var X: Transform3D = m.body_xf()
	var hd := Vector3(X.basis.x.x, 0, X.basis.x.z).normalized()
	var to: Vector3 = (goal as Vector3) - X.origin
	to.y = 0.0
	var weit := to.length()
	if weit < 0.20 or goal_reached:
		goal_reached = true
		plan = "angekommen"
		return Vector3.ZERO
	var vor := to.dot(hd)
	var links := to.dot(Vector3(hd.z, 0, -hd.x))
	var err := atan2(links, vor)
	if weit < 0.7:
		plan = "seitwaerts"
		var v := Vector2(links, vor).normalized() * clampf(weit / 0.5, 0.4, 1.0)
		return Vector3(v.x, v.y, 0.0)
	if absf(err) > deg_to_rad(50.0):
		plan = "drehen"
		return Vector3(0, 0, signf(err))
	plan = "kurve"
	return Vector3(0, clampf(weit / 1.0, 0.4, 1.0) * (1.0 - 0.5 * minf(1.0, absf(err))), clampf(err / 0.5, -1.0, 1.0))


func _gestuerzt() -> void:
	zustand = "liegt"
	stuerze += 1
	_liegt = 0.0
	_gescheitert = false
	goal = null
	mode = ""
	seq_name = ""
	_geste = ""
	_geste_k = 0.0
	hand = {}
	_ohne_modul()
	_beine_lage()


func _beine_lage() -> void:
	"""the legs hold their angles (no more balance torques)"""
	for s in m.bein:
		m.bein[s]["art"] = "lage"
		m.bein[s]["tau"] = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
		for si in m.bein[s]["si"]:
			m.servos[si]["cmd"] = m.servos[si]["angle"]
			m.servos[si]["target"] = m.servos[si]["angle"]


func _aufstehen() -> void:
	_auf = AUFSTEHEN.new(m)
	_auf.start()
	_gescheitert = false
	zustand = "steht_auf"


func _uebergeben() -> void:
	if not _auf.uebergib(b):                              # (not steady yet: he goes on with step())
		return
	zustand = ""
	_soll = Vector3.ZERO
	_ruhe = 99.0
	_auf = null


func _festhalten() -> void:
	"""«Festhalten»: the pelvis hangs in the air, every drive goes to its slider"""
	if not gehalten:
		gehalten = true
		_ohne_modul()
		_beine_lage()
		zustand = ""


# ---- Arme und Kopf ---------------------------------------------------------------------------------------------------------------
func _gesten(dt: float) -> void:
	"""waving and looking round, only while he stands; ends by itself or as soon as he walks"""
	var an := _geste != "" and im_stand() and _ruhe > 0.3
	if an:
		_geste_t += dt
		var t := _geste_t
		if _geste == "winken":                                 # the right arm up, the forearm swings
			_geste_w = {"skr": 95.0, "sxr": 38.0, "elr": 82.0, "szr": 26.0 * sin(TAU * 1.1 * t), "hdr": 0.0, "ay": -12.0, "ah": 6.0}
			if t > 4.2:
				_geste = ""
		else:                                                  # head and trunk: left, right, up, middle
			var w := sin(TAU * t / 6.0)
			_geste_w = {"ay": 72.0 * w, "tz": 24.0 * w, "ah": 14.0 * sin(TAU * t / 3.0), "skl": -8.0 * w, "skr": 8.0 * w}
			if t > 6.0:
				_geste = ""
		if _geste == "" and mode == "ablauf":
			mode = ""
			seq_name = ""
	_geste_k = move_toward(_geste_k, 1.0 if an else 0.0, dt / 0.9)
	if _geste_w.is_empty():
		return
	var k := _geste_k * _geste_k * (3.0 - 2.0 * _geste_k)
	var ruhe: Dictionary = m.stand_winkel()
	for id in _geste_w:
		if not id in ["ay", "ah"]:                             # (the head: _blicken)
			m.set_target(id, lerpf(float(ruhe[id]), float(_geste_w[id]), k))
	if _geste_k <= 0.0:
		_geste_w = {}


func _blicken(dt: float) -> void:
	arm.jetzt = arm.jetzt.move_toward(arm.blick, 140.0 * dt)
	var z: Vector2 = arm.jetzt
	if _geste_w.has("ay"):
		z = z.lerp(Vector2(_geste_w["ay"], _geste_w["ah"]), _geste_k)
	if not hand.has("ay"):
		m.set_target("ay", z.x)
	if not hand.has("ah"):
		m.set_target("ah", z.y)


# ---- was macht er ------------------------------------------------------------------------------------------------------------------
static func uebersetzt(T, t: String) -> String:
	"""«Stufe zu hoch (12 cm)»: the numbers are put in after the translation"""
	var re := RegEx.new()
	re.compile("\\d+")
	var zahlen := re.search_all(t).map(func(x): return int(x.get_string()))
	if zahlen.is_empty():
		return T.t(t)
	var muster: String = T.t(re.sub(t, "%d", true))
	return muster % zahlen if muster.count("%d") == zahlen.size() else t


func hinweis(T) -> String:
	"""his state in words, "" = nothing special"""
	match zustand:
		"steht_auf":
			return T.t("Steht auf") + (" · " + T.t(str(_auf.phase)) if _auf != null and str(_auf.phase) != "" else "")
		"liegt":
			if _gescheitert:
				return T.t("Umgefallen, er kommt nicht hoch: «Neu aufstellen» (R)")
			return T.t("Umgefallen") + ("" if selbst_auf else ": " + T.t("«Neu aufstellen» (R)"))
		"rennt":
			return uebersetzt(T, str(_renn.grund)) if str(_renn.grund) != "" else "" if str(_renn.phase) == "rennt" else T.t(str(_renn.phase))
		"springt":
			return T.t("Springt") + " · " + T.t(str(_akt.phase))
		"kunst":
			return T.t(str(KUNST_R.filter(func(e): return e[0] == _akt_name)[0][1])) + " · " + T.t(str(_akt.phase))
	if not bereit():
		return ""
	if _hinweis != "" and _hinweis_t < HINWEIS_S:
		return ("" if _hinweis_satz else T.t("Springt nicht") + ": ") + uebersetzt(T, _hinweis)
	if not _sperre.is_empty() and str(b.grund) == "":
		return uebersetzt(T, str(_sperre["grund"]))
	var g = b.get("grund")
	if g != null and str(g) != "":
		return uebersetzt(T, str(g))
	if str(b.phase) != "stand" and _ruhe > RUHE_S:
		return T.t("Fängt sich ab")
	return ""


func werte() -> Dictionary:
	return {"zustand": zustand, "phase": str(b.phase) if b != null else "", "grund": str(b.get("grund")) if b != null and b.get("grund") != null else "", "stuerze": stuerze,
			"gang": gang, "springt_selbst": springt_selbst, "warum_nicht": _hinweis if _hinweis_t < HINWEIS_S else "", "gebremst": str(_sperre.get("grund", "")), "sprung": letzter_sprung,
			"selbst_auf": selbst_auf, "soll": [_soll.x, _soll.y, _soll.z], "blick": [arm.blick.x, arm.blick.y], "stoss_n": stoss_n}
