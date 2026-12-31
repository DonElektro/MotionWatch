extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2: der Hangschutz beim Mitfahren und am Zugbügel (gebraucht von roboter_fahrzeug_wagen_fahren.gd).
## Er tastet den Boden auf dem Weg vor den Rädern ab (rückwärts: dahinter; beim Lenken im Bogen) und rechnet für jede Stelle aus, wie der Wagen
## dort stünde: Längs- und Querneigung, wie sich der Fahrer dort lehnt, Schwerpunkt. Daraus:
##   quer      Kipp-Reserve zur Seite in m/s² (wie a_kipp(), beim sanften Bremsen) unter QUER_HALT: er hält vorher an
##   runter    die drei Bremsen könnten ihn dort nicht mehr sicher anhalten (Haftung, Kippen nach vorne): er hält vorher an
##   hinauf    das Klapprad würde abheben: er hält vorher an
##   Schwung   legt sich der Boden schnell quer, hat der Wagen Schwung um die Längsachse und kippt weiter, als er im Stand kippte. Damit die
##             Reserve dafür reicht (Drehenergie < Hubarbeit bis zur Kippgrenze), fährt er dort langsamer
##   Halt      nie mitten im steilen Stück: kommt danach eine schlechte Stelle, hält er oben an
##   Tempo     steil hinunter und schräg nur im Schritttempo; er bremst so früh, dass er dort schon langsam ist
## Steht er schon schlechter als diese Grenzen, darf er weiterfahren, solange es auf dem Weg nicht noch schlechter wird.
## Er gibt nur ein Höchsttempo (v_max) und einen Grund (halt) an. Keine Kraft hält den Wagen aufrecht: wer ihn schief hinstellt, kippt um.

const TAKT := 6                        # Schritte zwischen zwei Messungen
const RASTER := 0.25                   # m
const SCHRITT := 1.1                   # m/s: Schritttempo steil hinunter
const STEIL := [12.0, 20.0]            # °: ab hier langsamer … ab hier im Schritttempo
const BREMST := 1.2                    # m/s²: so sanft bremst er auf eine Stelle hin
const ABSTAND := 0.35                  # m vor der Stelle bleibt er stehen
const NACH_STEIL := 1.5                # m: so weit schaut er über ein steiles Stück hinaus
const NICK_FEDER := 0.08               # rad: so viel weiter neigt er sich längs auf seinen Federn höchstens
const WEIT_MAX := 12.0
const QUER_HALT := 0.8                # m/s²
const BREMS_HALT := 0.7                # m/s²: so viel Bremse muss übrig bleiben
const HOCH_HALT := 0.0                 # m/s²: so stark müsste er dort noch anfahren können
const SCHWUNG := 1.1                   # 1/s: Drehgeschwindigkeit / Kipp-Winkel, den er noch hat (aus der Energie: rund 3 wäre die Grenze)
const FENSTER := 2                     # Rasterschritte: auf diesem Weg wird die Drehung gemessen
const GRENZEN := {"quer": QUER_HALT, "runter": BREMS_HALT, "hinauf": HOCH_HALT}

var w                                  # roboter_fahrzeug_wagen.gd
var _f: WeakRef                        # roboter_fahrzeug_wagen_fahren.gd (weak: it holds this one)
var v_max := INF                       # m/s
var halt := ""                         # quer | runter | hinauf: darum hält er an
var langsam := false                   # er fährt wegen des Hangs langsamer
var _nr := 0
var _r := 0.0
var _schlecht := {}                    # so schlecht stand er schon, als er unter die Grenze kam


func _init(wagen, f) -> void:
	w = wagen
	_f = weakref(f)


func null_stellen() -> void:
	v_max = INF
	halt = ""
	langsam = false
	_nr = 0
	_r = 0.0
	_schlecht = {}


func schritt(richtung: float) -> void:
	"""richtung: + vorwärts, − rückwärts, 0 = er will stehen"""
	if richtung == 0.0:
		null_stellen()
		return
	if signf(richtung) != _r:
		null_stellen()
		_r = signf(richtung)
	_nr += 1
	if _nr % TAKT == 1:
		_messen()


func _messen() -> void:
	var f = _f.get_ref()
	var xf: Transform3D = w._xf()
	var L: float = f.radstand()
	var spur := float(w.bp["spur"])
	var v := absf(w.tempo)
	var krumm := tan(float(f.rad.phi_t)) / L               # + = left
	var yaw := atan2(-xf.basis.x.z, xf.basis.x.x)
	var o: Vector3 = xf * Vector3(float(w._rad_x()[0]), w.h_lokal(0.0), 0)
	var p := Vector2(o.x, o.z)
	var y := o.y
	var weit := clampf(v * v / (2.0 * BREMST) + v * 0.3 + 1.2, 1.5, WEIT_MAX)
	var vm := INF
	var grund := ""
	var brems := BREMST
	var hoechst: float = f.hoechst()
	var rollen := []
	var steht_gut := 0.0                                   # m: bis hier könnte er gut stehen bleiben
	var i := -1
	while true:
		i += 1
		var s := i * RASTER
		if s > weit:
			break
		var vor := Vector2(cos(yaw), -sin(yaw))
		var re := Vector2(-vor.y, vor.x) * spur * 0.5       # to the right
		var hoch := []
		for q in [p - re, p + re, p + vor * L]:
			var b = w._boden_unter(Vector3(q.x, y, q.y), 1.2)
			if b == null:
				break
			hoch.append(float(b))
		if hoch.size() < 3:                                # no ground known there: nothing to say about it
			break
		y = (float(hoch[0]) + float(hoch[1])) * 0.5
		var st := stelle(atan2(float(hoch[2]) - y, L), atan2(float(hoch[0]) - float(hoch[1]), spur))
		if _r < 0.0 or float(st["laengs"]) > 0.0:
			st["runter"] = INF
		if i == 0:
			for k in GRENZEN:
				if float(st[k]) >= float(GRENZEN[k]):
					_schlecht.erase(k)
				elif not _schlecht.has(k):
					_schlecht[k] = float(st[k])
		brems = minf(brems, clampf(float(st["runter"]) * 0.6, 0.4, BREMST))
		var frei := maxf(0.0, s - v * 0.1)
		var ab := -rad_to_deg(float(st["laengs"])) * _r
		if ab > STEIL[1]:                                    # what comes after the steep piece? (he cannot stop well on it)
			weit = maxf(weit, minf(s + NACH_STEIL, WEIT_MAX))
		var grenze := INF
		for k in GRENZEN:                                  # worse than allowed, and worse than he already stands
			if i > 0 and float(st[k]) < minf(float(GRENZEN[k]), float(_schlecht.get(k, INF)) - 0.15):
				grund = k
				frei = maxf(0.0, minf(s - ABSTAND, steht_gut) - v * 0.1)
				grenze = 0.0
				break
		rollen.append(float(st["roll"]))
		if grenze > 0.0:
			grenze = lerpf(maxf(hoechst, SCHRITT), SCHRITT, smoothstep(STEIL[0], STEIL[1], ab)) if ab > STEIL[0] else INF
			var schraeg := clampf(float(st["quer"]), 0.0, 2.0) * 0.5
			if schraeg < 1.0 and i > 0:
				grenze = minf(grenze, maxf(0.8, hoechst * schraeg))
			if absf(krumm) > 0.02:
				grenze = minf(grenze, maxf(0.5, sqrt(maxf(0.0, float(st["quer"]) - QUER_HALT) / absf(krumm))))
			var dreh := absf(float(rollen[-1]) - float(rollen[maxi(0, i - FENSTER)])) / (FENSTER * RASTER)
			if dreh > 0.03:
				var v_dreh := maxf(0.5, SCHWUNG * maxf(0.0, float(st["quer"])) / float(w._g()) / dreh)
				vm = minf(vm, sqrt(v_dreh * v_dreh + 2.0 * brems * maxf(0.0, frei - FENSTER * RASTER)))
		vm = minf(vm, sqrt(grenze * grenze + 2.0 * brems * frei))
		if grund != "":
			break
		if ab < STEIL[1] or i == 0:
			steht_gut = s
		p += vor * (RASTER * _r)
		yaw += krumm * RASTER * _r
	langsam = vm < hoechst - 0.05
	if grund != "" and (vm < 0.35 or halt != "" and vm < 0.8):     # there: he stays until the way is another one
		vm = 0.0
		halt = grund
	else:
		halt = ""
	v_max = vm


func stelle(laengs: float, quer: float) -> Dictionary:
	"""wie stünde er dort? laengs: + = Bug höher, quer: + = rechts tiefer (rad) -> Reserven in m/s²"""
	var f = _f.get_ref()
	var g: float = w._g()
	var h: float = w.com_lokal.y + w.h_mitte
	var L: float = f.radstand()
	var teil: float = f.M_RUMPF / w.total_mass if f.fahrer_kg() > 0.0 else 0.0
	var x: float = w.com_lokal.x - float(w._rad_x()[0]) - float(f.lehnt) * teil       # sitting upright
	var z: float = absf(w.com_lokal.z - float(f.lehnt_z) * teil)
	# on its springs it leans further than the ground, along (front wheel and big wheels in line, up to the stops) and across (with the anti-roll bar)
	var last: float = w.total_mass * g * h
	var hinten := float(w.p["feder_rad"][0]) * 2000.0
	var steif: float = L * L * f.rad.FEDER * hinten / (f.rad.FEDER + hinten)
	var nickt := laengs + clampf(laengs * last / maxf(steif - last, steif * 0.3), -NICK_FEDER, NICK_FEDER)
	steif = (hinten * 0.5 + 2.0 * f.STAB) * pow(float(w.bp["spur"]), 2.0) * 0.5
	var liegt := absf(quer) * steif / maxf(steif - last, steif * 0.3)
	var v := x - h * sin(nickt)
	if v < f.VOR_MIN:
		v = minf(f.VOR_MIN, v + float(f.LEHNEN[1]) * teil)
	elif v > f.VOR_MAX:
		v = maxf(f.VOR_MAX, v + float(f.LEHNEN[0]) * teil)
	var berg := minf(0.6 * tan(absf(quer)), f.LEHN_QUER) * teil if absf(quer) > 0.05 else 0.0
	var b := float(w.bp["spur"]) * 0.5 * clampf((L - v - h * 0.08) / L, 0.05, 1.0) + berg - z      # (0.8 m/s²: braking gently)
	var bd: Dictionary = w.BODEN.get(_boden(), w.BODEN["labor"])
	var mu := float(bd["mu"]) * float(w.bp["haftung"])
	var zug := 0.0
	if f.ziel == "buegel":
		zug = f.buegel.zug_am_hang(sin(laengs)) * f.buegel.GRIFF.y / w.total_mass
	return {"laengs": laengs, "roll": quer, "quer": g * (b / h * cos(liegt) - sin(liegt)),
			"runter": minf(g * (0.9 * mu * cos(laengs) + minf(0.0, sin(laengs))), g * 0.85 * (L - v) / h),
			"hinauf": (g * (v - f.VOR_REST) - zug) / h}


func _boden() -> String:
	for q in w.raeder:
		if bool(q["kontakt"]) and str(q.get("boden", "")) != "":
			return str(q["boden"])
	return "labor"
