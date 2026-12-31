extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkt 4): Licht. Vorne und hinten sitzt je eine Leiste mit Weiss, Rot und Blinker: das Weisse
## leuchtet in Fahrtrichtung, das Rote hinten - rückwärts tauschen sie. Bremslicht (heller rot), Blinker (orange, 1.5 Hz),
## Campinglicht (warm, gedimmt: Laterne im Zelt; ohne Zelt ein Lichtband unter dem Deckel). Teil von roboter_fahrzeug_wagen_aufbau.gd.
## Betriebsarten: aus (nur der Blinker, wenn er gesetzt ist) · auto (beim Fahren, beim Gehen und NACHLAUF Sekunden danach, im Dunkeln immer) · ein.
## Eingaben vom Wagen, falls es sie gibt (sonst aus Tempo und Kräften): blinker (−1 links / 0 / 1 rechts), bremst, rueckwaerts; tempo.
## Lite: keine echten Lichtquellen, nur leuchtende Flächen. Sonst höchstens drei (Scheinwerfer, Rot, Camping), ohne Schatten.
## Strom: watt() aus den Lampen, die jetzt an sind (Annahmen in P).

const Quality = preload("res://scripts/quality.gd")
const ARTEN := ["aus", "auto", "ein"]
const HZ := 1.5
const NACHLAUF := 20.0                 # s
const BREMS_S := 2.0                   # s: so lange leuchtet das Bremslicht nach dem Halt noch
const TOTBAND := 0.06                  # m/s: darunter steht er
const WECHSEL_S := 0.3                 # s: so lange rollt er andersherum, bis Weiss und Rot tauschen
const P := {"weiss": 10.0, "rot": 1.0, "brems": 4.0, "blink": 4.0, "camping": 2.0}      # W
const TAG := 0.10                      # am Tag sieht man vom Licht am Boden fast nichts (nachts und in der Höhle: dunkel = true)
const WEISS := Color(0.95, 0.97, 1.0)
const ROT := Color(1.0, 0.06, 0.03)
const ORANGE := Color(1.0, 0.30, 0.0)
const WARM := Color(1.0, 0.68, 0.36)
const LEISTE_H := 0.558                # über dem Boden

var w
var modus := "aus"
var camping := false
var dunkel := false                    # von aussen (Höhle, Nacht)
var vorne := 1                         # Fahrtrichtung: +1 / −1
var an := false                        # Weiss und Rot leuchten
var brems := false
var blink := 0                         # −1 / 0 / 1
var blink_hell := false                # gerade in der hellen Hälfte
var im_zelt := false
var _t := 0.0
var _seit := 999.0                     # s seit der letzten Bewegung
var _anders := 0.0
var _mat := {}                         # Gruppe -> Material
var _spot: SpotLight3D = null
var _rot: OmniLight3D = null
var _warm: OmniLight3D = null
var _laterne: Node3D = null
var _alt := {}


func _init(wagen) -> void:
	w = wagen


func setze(m: String) -> bool:
	if not (m in ARTEN):
		return false
	modus = m
	return true


func _glas(k: String, col: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = col.lerp(Color(0.5, 0.5, 0.5), 0.35).darkened(0.35)
	m.roughness = 0.25
	m.emission = col
	m.emission_energy_multiplier = 0.0
	m.emission_enabled = true
	_mat[k] = m
	return m


func bauen(rumpf: Node3D) -> void:
	_mat = {}
	_alt = {}
	_spot = null
	_rot = null
	_warm = null
	var kasten: Material = w._mat(Color(0.10, 0.11, 0.11), 0.6)
	var y: float = w.h_lokal(LEISTE_H)
	for e in [1, -1]:                                      # front, back
		var weiss := _glas("weiss%d" % e, WEISS)
		var rot := _glas("rot%d" % e, ROT)
		for s in [-1, 1]:
			w._kasten(rumpf, Vector3(0.022, 0.044, 0.196), Vector3(e * 0.499, y, s * 0.196), kasten)
			for t in [[0.128, 0.044, rot], [0.192, 0.070, weiss], [0.262, 0.044, null]]:
				var m: Material = t[2] if t[2] != null else (_mat["blink%d" % s] if _mat.has("blink%d" % s) else _glas("blink%d" % s, ORANGE))
				w._kasten(rumpf, Vector3(0.008, 0.032, t[1]), Vector3(e * 0.512, y, s * t[0]), m)
	var warm := _glas("camping", WARM)
	for s in [-1, 1]:                                      # strips under the edge of the lid
		w._kasten(rumpf, Vector3(0.84, 0.007, 0.008), Vector3(0, w.h_lokal(0.594), s * 0.302), warm)
	# the lantern hangs from the ridge of the tent
	_laterne = Node3D.new()
	_laterne.name = "laterne"
	_laterne.position = Vector3(0, w.h_lokal(0.62 + 0.70), 0)
	rumpf.add_child(_laterne)
	w._zyl(_laterne, 0.034, 0.07, Transform3D(), warm)
	w._zyl(_laterne, 0.038, 0.014, Transform3D(Basis(), Vector3(0, 0.042, 0)), kasten)
	w._zyl(_laterne, 0.038, 0.012, Transform3D(Basis(), Vector3(0, -0.041, 0)), kasten)
	w._zyl(_laterne, 0.002, 0.10, Transform3D(Basis(), Vector3(0, 0.098, 0)), kasten)
	if not Quality.lite():
		_spot = SpotLight3D.new()
		_spot.light_color = WEISS
		_spot.light_energy = 2.6
		_spot.spot_range = 14.0
		_spot.spot_angle = 46.0
		_spot.spot_attenuation = 0.8
		_spot.spot_angle_attenuation = 1.4
		_rot = OmniLight3D.new()
		_rot.light_color = ROT
		_rot.omni_range = 1.1
		_warm = OmniLight3D.new()
		_warm.light_color = WARM
		_warm.omni_range = 1.3
		for l in [_spot, _rot, _warm]:
			(l as Light3D).shadow_enabled = false
			(l as Light3D).visible = false
			rumpf.add_child(l)
		if w.g != 1.0:                                     # (a light does not grow with its node)
			_spot.spot_range *= w.g
			_rot.omni_range *= w.g
			_warm.omni_range *= w.g
	bild()


func steht_neu() -> void:
	vorne = 1
	_anders = 0.0


func _feld(k: String) -> Variant:
	return w.get(k)


func schritt(dt: float) -> void:
	var v: float = w.tempo
	var bewegt := absf(v) > TOTBAND or absf(w.fig_v) > TOTBAND
	_seit = 0.0 if bewegt else minf(_seit + dt, 999.0)
	var rw = _feld("rueckwaerts")
	if rw != null:
		vorne = -1 if bool(rw) else 1
	else:                                                  # (standing for a while: forwards again)
		_anders = _anders + dt if v * vorne < -TOTBAND or (vorne < 0 and _seit > 3.0) else 0.0
		if _anders > WECHSEL_S:
			vorne = -vorne
			_anders = 0.0
	an = modus == "ein" or (modus == "auto" and (dunkel or _seit < NACHLAUF))
	var br = _feld("bremst")
	if br == null:                                         # the wheels hold it back: motors or discs against the motion, or let go
		var f: float = w.motorkraft + w.scheibenkraft
		br = absf(v) > TOTBAND and (f * v < 0.0 and absf(f) > 15.0 or not w.angekuppelt)
	brems = bool(br) and an and _seit < BREMS_S            # (parked on its brakes it does not glow all night)
	var bl = _feld("blinker")
	var neu := clampi(int(bl), -1, 1) if bl != null else 0
	if neu != blink:
		blink = neu
		_t = 0.0                                           # (it starts bright)
	_t = fmod(_t + dt, 1.0 / HZ)
	blink_hell = blink != 0 and _t < 0.5 / HZ
	if w.soc <= 0.0:                                       # empty battery: everything is dark
		an = false
		brems = false
		blink_hell = false
	bild()


func camping_an() -> bool:
	return camping and w.soc > 0.0


func watt() -> float:
	return (P["weiss"] + P["rot"] if an else 0.0) + (P["brems"] if brems else 0.0) + (P["blink"] if blink_hell else 0.0) + (P["camping"] if camping_an() else 0.0)


func leuchten() -> Dictionary:
	"""was jetzt leuchtet, je Lampe 0 … 1 (rot: 0.35 Schlusslicht, 1 Bremslicht)"""
	var hinten := (1.0 if brems else (0.35 if an else 0.0))
	return {"vorne_weiss": 1.0 if an and vorne > 0 else 0.0, "hinten_weiss": 1.0 if an and vorne < 0 else 0.0,
			"vorne_rot": hinten if vorne < 0 else 0.0, "hinten_rot": hinten if vorne > 0 else 0.0,
			"blinker_links": 1.0 if blink_hell and blink < 0 else 0.0, "blinker_rechts": 1.0 if blink_hell and blink > 0 else 0.0,
			"camping": 1.0 if camping_an() else 0.0}


func bild() -> void:
	var l := leuchten()
	l["zelt"] = im_zelt
	l["dunkel"] = dunkel
	if l == _alt or _mat.is_empty():
		return
	_alt = l
	_glueht("weiss1", 3.0 * float(l["vorne_weiss"]))
	_glueht("weiss-1", 3.0 * float(l["hinten_weiss"]))
	_glueht("rot1", 2.6 * float(l["vorne_rot"]))
	_glueht("rot-1", 2.6 * float(l["hinten_rot"]))
	_glueht("blink-1", 1.8 * float(l["blinker_links"]))
	_glueht("blink1", 1.8 * float(l["blinker_rechts"]))
	_glueht("camping", 1.6 * float(l["camping"]))
	if is_instance_valid(_laterne):
		_laterne.visible = im_zelt
	if _spot == null or not is_instance_valid(_spot):
		return
	var y: float = w.h_lokal(LEISTE_H)
	var hell := 1.0 if dunkel else TAG
	_spot.visible = an
	_spot.light_energy = 2.6 * hell
	_spot.spot_angle_attenuation = 1.4 if dunkel else 4.0      # (by day a soft edge)
	_spot.transform = Transform3D(Basis(Vector3.UP, -PI * 0.5 * vorne) * Basis(Vector3.RIGHT, -deg_to_rad(7.0)), Vector3(vorne * 0.53, y, 0))
	var r := maxf(float(l["vorne_rot"]), float(l["hinten_rot"]))
	_rot.visible = r > 0.0
	_rot.light_energy = 0.55 * r * hell
	_rot.position = Vector3(-vorne * 0.70, y, 0)
	_warm.visible = camping_an()
	_warm.light_energy = (1.6 if im_zelt else 0.8) * (1.0 if dunkel else 0.35)
	_warm.position = _laterne.position + Vector3(0, -0.08, 0) if im_zelt else Vector3(0, w.h_lokal(0.52), 0.46)


func _glueht(k: String, e: float) -> void:
	(_mat[k] as StandardMaterial3D).emission_energy_multiplier = e


func info() -> Dictionary:
	var d := leuchten()
	d.merge({"modus": modus, "an": an, "bremslicht": brems, "blinker": blink, "watt": watt(), "echt": _spot != null})
	return d
