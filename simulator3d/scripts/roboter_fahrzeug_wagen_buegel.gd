extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2: der Zugbügel. Der Wagen fährt auf seinen drei Rädern (roboter_fahrzeug_wagen_fahren.gd: Antrieb, Lenkung,
## Kurvenbremse), die Figur geht, joggt oder rollt auf Inlineskates hinter ihm her und hält den Bügel mit Gas und Lenkung.
##
## Kraft am Bügel: Arme = Feder mit Dämpfer (implizit gerechnet) zwischen Griff und Händen, in der Richtung Figur → Griff, auf den
## Wagen und gegengleich auf die Figur, beide am Griff (f_wagen, f_figur; Prüfung: Summe 0).
## Figur: ein Massepunkt von 75 kg, der seinem Griff nachläuft wie ein Anhänger (vorwärts nur in Blickrichtung, quer halten sie die Füsse).
##   m · dv = Bügel + Beine − Hang − Rollen − Luft
##   zu Fuss: die Beine tragen den grössten Teil selbst und lassen sich mit ZUG_ZIEL ziehen, am Hang gibt sie HANG_TEIL an den Bügel ab;
##   wird das Klapprad leicht (steil hinauf), lässt sie sich weniger ziehen
##   Inlineskates: die Beine tun nichts, sie wird nur gezogen (im Stand hält sie die Bremse)
## Loslassen: Motoren aus, der Wagen bremst sanft (Totmannschalter). Zieht es mit mehr als GRIFF_MAX, lässt sie selbst los.
## Vereinfacht: sie fällt nicht um; am Bügel gibt es keine Kraft nach oben oder unten.

const GRIFF := Vector2(-1.0, 1.0)      # x hinter der Mitte des Wagens, Höhe
const GRIFF_Z := 0.22
const ARM := 0.36                      # m: Griff vor der Figur, ohne Kraft
const MASSE := 75.0
const K_ARM := 1500.0                  # N/m
const C_ARM := 260.0                   # N·s/m
const GRIFF_MAX := 320.0               # N
const BEINE_MAX := 260.0               # N
const HANG_TEIL := 0.35
const RUECKWAERTS := 2.0               # km/h
const LENK_MAX := 18.0                 # °: enger käme sie hinter dem Bügel nicht mehr herum
const LUFT := 0.36
const ROLLEN := 0.02                   # Inlineskates
# Inlineskates: ihr ganzes Gewicht am Hang zieht 1 m über dem Boden nach hinten; steiler als rund 4° hinauf hält er an (zu_steil)
const GANGARTEN := [["gehen", "Gehen"], ["joggen", "Joggen"], ["skates", "Inlineskates"]]      # km/h dazu: p["v_…"] des Wagens (GRENZEN_W)
const ZUG_ZIEL := {"gehen": 25.0, "joggen": 40.0, "skates": 0.0}

var w                                  # roboter_fahrzeug_wagen.gd
var _fahrt_w: WeakRef                  # (weak: «fahrt» holds this one, two that hold each other are never freed)
var fahrt:                             # roboter_fahrzeug_wagen_fahren.gd
	get:
		return _fahrt_w.get_ref()
var gangart := "gehen"
var tempo := 6.0                       # km/h, Höchsttempo dieser Gangart
var zug := 0.0                         # N, geglättet: + = der Wagen zieht die Figur, − = sie stösst ihn
var zug_roh := 0.0
var f_wagen := Vector3.ZERO            # N dieser Schritt
var f_figur := Vector3.ZERO
var beine := 0.0                       # N, + = vorwärts
var v := 0.0                           # m/s der Figur, vorwärts
var leicht := 1.0                      # 0 … 1: so viel davon lässt sie sich ziehen
var _zu_viel := 0.0
var _weg := 0.0
var _teile := {}


func _init(wagen, f) -> void:
	w = wagen
	_fahrt_w = weakref(f)
	werte_holen()


func grenze() -> float:
	return tempo


func werte_holen() -> void:
	"""Gangart und Tempo, wie sie am Wagen gewählt sind"""
	gangart = GANGARTEN[int(roundf(float(w.p["gangart"])))][0]
	tempo = float(w.p["v_" + gangart])


func an() -> bool:
	return fahrt.ziel == "buegel" and w.angekuppelt and not fahrt.umbau()


func griff_lokal() -> Vector3:
	return Vector3(GRIFF.x, w.h_lokal(GRIFF.y), 0)


func fassen() -> void:
	v = 0.0
	zug_roh = 0.0
	_zu_viel = 0.0


func hinstellen() -> void:
	fassen()
	zug = 0.0
	if fahrt.ziel != "buegel":
		return
	var xf: Transform3D = w._xf()
	w.fig_yaw = fahrt._yaw()
	w.fig_pos = xf * Vector3(GRIFF.x - ARM, w.h_lokal(0.0), 0)
	w.fig_v = 0.0


func losgelassen() -> void:
	f_wagen = Vector3.ZERO
	f_figur = Vector3.ZERO
	zug_roh = 0.0


func schritt(dt: float) -> void:
	f_wagen = Vector3.ZERO
	f_figur = Vector3.ZERO
	if fahrt.ziel != "buegel" or fahrt.umbau():
		zug = 0.0
		return
	var hang := _hang()                                    # sine of the slope under her in her direction
	var gl: float = w._g()
	if not w.angekuppelt:                                  # let go: she stops (skates: she brakes with the heel)
		v = move_toward(v, 0.0, (1.5 if gangart == "skates" else 2.5) * dt)
		zug = lerpf(zug, 0.0, clampf(dt * 4.0, 0.0, 1.0))
		_weiter(dt, hang)
		return
	var xf: Transform3D = w._xf()
	var gr: Vector3 = xf * griff_lokal()
	var d: Vector3 = gr - (w.fig_pos as Vector3)
	d.y = 0.0
	var l := d.length()
	if v >= -0.02 and l > 0.15 and absf(w.tempo) > 0.03:        # she follows the handle like a trailer
		w.fig_yaw = atan2(-d.z, d.x)
	elif v < -0.02:                                        # backwards: she steps back in line with the wagon
		w.fig_yaw = rotate_toward(w.fig_yaw, fahrt._yaw(), 1.0 * dt)
		var quer := xf.basis.z
		var ab: float = ((w.fig_pos as Vector3) - xf.origin).dot(quer)
		w.fig_pos -= quer * clampf(ab, -0.4 * dt, 0.4 * dt)
	var vor: Vector3 = w._vor()
	var entlang := (vor * sqrt(1.0 - hang * hang) + Vector3(0, hang, 0)).normalized()
	var aus := d.dot(vor) - ARM
	var rl: Vector3 = gr - xf * w.com_lokal
	var v_gr: Vector3 = w._v() + (w._om() as Vector3).cross(rl)
	var dv := v_gr.dot(entlang) - v
	var im: float = 1.0 / w.total_mass + 1.0 / MASSE
	var F := (K_ARM * (aus + dt * dv) + C_ARM * dv) / (1.0 + im * (K_ARM * dt * dt + C_ARM * dt))
	_zu_viel = _zu_viel + dt if absf(F) > GRIFF_MAX or aus > 0.35 or aus < -0.33 else 0.0
	F = clampf(F, -GRIFF_MAX, GRIFF_MAX)
	f_wagen = -entlang * F
	f_figur = entlang * F
	w._kraft(f_wagen, gr - xf.origin)
	zug_roh = F
	zug = lerpf(zug, F, clampf(dt / 0.3, 0.0, 1.0))
	# her legs
	var steil := MASSE * gl * hang
	var rest := 0.0
	var ruhe: bool = fahrt.steht and absf(v) < 0.4
	if gangart == "skates":
		rest = ROLLEN * MASSE * gl * tanh(v / 0.05) + LUFT * v * absf(v)
		beine = clampf(steil + rest - v * 60.0, -150.0, 150.0) if ruhe else 0.0
	else:
		rest = LUFT * v * absf(v)
		var s := clampf(absf(v) / 0.8, 0.0, 1.0)
		var voll := (HANG_TEIL * maxf(steil, 0.0) + float(ZUG_ZIEL[gangart])) * GRIFF.y
		leicht = clampf((w.total_mass * gl * (float(fahrt._vor()) - 0.015) - 0.3 * (w.total_mass * (w.com_lokal.y + w.h_mitte) + MASSE)) / maxf(voll, 1.0), 0.0, 1.0)
		beine = clampf(steil * (1.0 - HANG_TEIL * s * leicht) - float(ZUG_ZIEL[gangart]) * leicht * clampf(v / 0.8, 0.0, 1.0) + rest, -BEINE_MAX, BEINE_MAX)
	v += (F + beine - steil - rest) / MASSE * dt
	_weiter(dt, hang)
	if _zu_viel > 0.15:
		w.loslassen()


func zug_erwartet() -> float:
	"""N: so viel zieht sie in Fahrt ohne Beschleunigung nach hinten (für den Anfahrschutz)"""
	var S: float = MASSE * w._g() * _hang()
	if gangart == "skates":
		return maxf(0.0, S + ROLLEN * MASSE * w._g())
	return maxf(0.0, (S * HANG_TEIL + float(ZUG_ZIEL[gangart])) * leicht)


func zug_am_hang(steigung: float) -> float:
	"""N: so viel zieht sie an einer Stelle mit dieser Steigung (Sinus) mindestens nach hinten (Hangschutz; zu Fuss gibt sie nach)"""
	return maxf(0.0, MASSE * w._g() * (steigung + ROLLEN)) if gangart == "skates" else 0.0


func _hang() -> float:
	var vor: Vector3 = w._vor()
	var a = w._boden_unter((w.fig_pos as Vector3) + vor * 0.15, 0.6)
	var b = w._boden_unter((w.fig_pos as Vector3) - vor * 0.15, 0.6)
	if a == null or b == null:
		return 0.0
	return clampf(sin(atan2(float(a) - float(b), 0.30)), -0.6, 0.6)


func _weiter(dt: float, hang: float) -> void:
	var weg := v * sqrt(1.0 - hang * hang) * dt
	w.fig_v = v
	w.fig_pos += w._vor() * weg
	w._weg_bild += weg
	var y = w._boden_unter(w.fig_pos, 0.6)
	if y != null:
		var lim := (0.5 + absf(v) * 1.3) * dt
		w.fig_pos.y += clampf(float(y) - w.fig_pos.y, -lim, lim)


# ---- Bild -----------------------------------------------------------------------------------------------------------------------
func bild_bauen(bei: Node3D) -> void:
	var alu: Material = w._mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	_teile = {}
	for k in ["holm-1", "holm1", "quer"]:
		_teile[k] = w._zyl(bei, 0.014, 1.0, Transform3D(), alu)
	for k in ["griff-1", "griff1"]:
		_teile[k] = w._zyl(bei, 0.019, 0.13, Transform3D(), w._mat(Color(0.12, 0.13, 0.13)))
	_teile["hebel"] = w._kasten(bei, Vector3(0.04, 0.03, 0.07), Vector3.ZERO, w._mat(Color(0.9, 0.55, 0.1)))


func bild_weg() -> void:
	for t in _teile.values():
		if is_instance_valid(t):
			(t as Node).queue_free()
	_teile = {}


func _hand(s: int) -> Vector3:
	"""der Griff (Rahmen des Wagens); der Bügel dreht sich mit der Lenkung etwas mit"""
	return griff_lokal() + Basis(Vector3.UP, fahrt.rad.phi * 0.5) * Vector3(0, 0, s * GRIFF_Z)


func bild() -> void:
	var f := float(fahrt.werte["buegel"])
	for k in _teile:
		(_teile[k] as Node3D).visible = f > 0.01
	if f <= 0.01 or _teile.is_empty():
		return
	var fuss := Vector3(-0.49, w.h_lokal(0.36), 0)
	var q := Basis(Vector3.UP, fahrt.rad.phi * 0.5)
	var mitte := fuss.lerp(griff_lokal(), f)
	for s in [-1, 1]:
		fahrt.rad.stab(_teile["holm%d" % s], fuss + Vector3(0, 0, s * 0.162), mitte + Vector3(0, -0.02, s * 0.12))
		(_teile["griff%d" % s] as Node3D).transform = Transform3D(q * Basis(Vector3.RIGHT, PI * 0.5), mitte + q.z * (s * GRIFF_Z))
	fahrt.rad.stab(_teile["quer"], mitte - q.z * (GRIFF_Z + 0.06), mitte + q.z * (GRIFF_Z + 0.06))
	(_teile["hebel"] as Node3D).transform = Transform3D(q, mitte + Vector3(0, -0.02, 0))


func figur_bild() -> bool:
	if fahrt.ziel != "buegel" or fahrt.umbau() or fahrt.gestuerzt:
		return false
	var fig = w.figur
	var dt: float = w.zeit() / float(Engine.physics_ticks_per_second)
	var xf: Transform3D = w._xf()
	xf.origin += w._v() * dt                               # (the wagon is drawn after this step, she is already there)
	var wo: Transform3D = w.figur_xf()
	var fx := Transform3D(wo.basis * float(w.g), wo.origin * float(w.g))
	if fig.is_inside_tree():
		fig.global_transform = fx
	else:
		fig.transform = fx
	var iv := wo.affine_inverse()
	var hand := [iv * (xf * _hand(-1)), iv * (xf * _hand(1))]
	fig.laufen(w._weg_bild, v, gangart, hand, w.angekuppelt)
	w._weg_bild = 0.0
	return true
