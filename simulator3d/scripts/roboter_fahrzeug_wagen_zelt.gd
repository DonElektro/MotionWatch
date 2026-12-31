extends RefCounted
## Roboter-Labor, Wanderwagen Schritt 2 (Nr. robi-4, Punkt 3): das Zelt auf dem Deckel. Zwei Klappen (je 50 cm) liegen auf dem Deckel und
## schwenken nach vorne und hinten aus: Liegefläche 200 × 60 cm. An jedem Klappen-Ende stehen zwei ausziehbare Stützen auf dem Boden,
## darüber ein Tunnelzelt mit vier Bögen und Eingang rechts. Teil von roboter_fahrzeug_wagen_aufbau.gd.
##
## Ablauf (Aufbau; Abbau umgekehrt): loslassen, falls die Figur noch hält (der Bug senkt sich wie immer) → Deichsel unter die
##   Ladefläche → Klappen auf → Stützen aus, sie heben den Bug an, bis die Liegefläche waagrecht ist → Zelt.
## Physik: die Stützen tragen ECHT. Jede ist eine Druckfeder mit Dämpfer zwischen Klappe und Boden (Strahl nach unten auf das Gelände),
##   alle vier zusammen implizit gelöst (_stuetzen_step), dazu Reibung am Fuss mit Haft-Anker. Sie drücken nur, sie ziehen nie: Hebt ein Ende ab, trägt es
##   nichts mehr. Es gibt keine Kraft, die den Wagen sonst hält. Wer im Zelt liegt, ist eine Last an seiner Stelle (person()).
## Länge der Stützen nach Gelände, begrenzt (L_MIN … L_MAX). Quer gleicht der Wagen höchstens QUER_AUS aus (sonst stünde ein Rad in der Luft),
##   der Rest bleibt schief. Geht es nicht, sagt pruefen() warum - vor dem ersten Handgriff.
## Masse: Klappen, Stützen und Zelt (M_ZELT) stecken in der Masse von Wanne, Deckel und Rahmen; offen liegen sie nur an anderer Stelle.
## Koordinaten der Bilder: Mitte der Liegefläche, X nach vorne, Z nach rechts. Längen in den Massen des kleinen Wagens (2 × / 4 × rechnet er).

const Quality = preload("res://scripts/quality.gd")

const KLAPPE := 0.50                   # m
const FLAECHE_H := 0.62                # Liegefläche über dem Boden = Oberkante des Deckels
const DICKE := 0.012
const STUETZE_X := 0.96                # Lage der vier Stützen
const STUETZE_Z := 0.285
const STUETZE_UNTER := 0.006           # Gelenk unter der Liegefläche
const L_MIN := 0.15
const L_MAX := 0.95
const K_STUETZE := 60000.0             # N/m
const C_STUETZE := 1500.0              # N·s/m
const K_FUSS := 15000.0                # N/m quer
const C_FUSS := 400.0
const MU_FUSS := 0.6
const ACHSEN := [Vector3.RIGHT, Vector3.UP, Vector3.BACK]
const HUB_V := 0.16                    # m/s: so schnell fahren die Stützen unter Last aus
const LEER_V := 0.7                    # … und ohne Last
const HEBEN := 0.022                   # m: so viel höher als im Stand (sonst trügen die Radfedern alles und die Stützen nichts)
const M_ZELT := 5.0                    # kg: zwei Klappen je 1.3, vier Stützen je 0.3, Zelt mit Gestänge 1.2
const HANG_MAX := 12.0                 # ° steiler wird nicht aufgebaut
const QUER_AUS := 5.0                  # °
const ZEIT := {"deichsel": 0.9, "klappen": 1.3, "beine": 0.6, "zelt": 2.0}
const HOCH := 0.86                     # m: Zelt innen in der Mitte
const HOCH_ENDE := 0.74                # … und an den äusseren Bögen
const BOEGEN := [-0.72, -0.36, 0.36, 0.72]
const TUER := 0.33                     # m: halbe Breite des Eingangs
const G_LUFT := 9.81

const STOFF := Color("#c9702f")
const STOFF_HELL := Color("#dd9350")
const SAUM := Color("#4a4f4c")

const GRUENDE := {
	"kippt": "Zelt: Der Wagen ist umgekippt.",
	"faehrt": "Zelt: Zuerst anhalten.",
	"bremse": "Zelt: Zuerst die Feststellbremse anziehen.",
	"faehrt_mit": "Zelt: Zuerst absteigen.",
	"gepaeck": "Zelt: Zuerst das Gepäck vom Deckel nehmen (höchstens 35 kg, alles in der Wanne).",
	"deckel": "Zelt: Zuerst den Deckel schliessen.",
	"haelt": "Zelt: Der Wagen hängt in der Luft («Festhalten» ist an).",
	"steil": "Zelt: Hier ist es zu steil (höchstens 12°).",
	"boden": "Zelt: Der Boden ist zu uneben, die Stützen reichen nicht.",
	"platz": "Zelt: Hier ist zu wenig Platz (2 m lang, 1,6 m hoch).",
}

var w                                  # roboter_fahrzeug_wagen.gd
var auf := false                       # Befehl
var deichsel := 0.0                    # 0 draussen … 1 unter der Ladefläche
var klappen := 0.0                     # 0 zu … 1 offen
var beine := 0.0                       # Stützen ausgeklappt
var zelt := 0.0                        # Zelt aufgestellt
var stuetzen := []                     # je {x, z, L (m), L_v, n (N), fuss (Welt), anker, boden}
var fest := false                      # die Stützen sind gesetzt
var p_kg := 0.0                        # Last im Zelt
var p_x := 0.0
var p_xi := 0.0                        # und wo
var p_ist := 0.0                       # davon jetzt schon auf der Liegefläche
var _ruhig := 0.0
var _hebt_t := 0.0
var _v_alt := Vector3.INF              # für _stuetzen_step
var _om_alt := Vector3.ZERO
var _eigen_v := Vector3.ZERO           # was die Stützen im letzten Schritt an der Geschwindigkeit änderten
var _eigen_om := Vector3.ZERO
var _fremd_v := Vector3.ZERO           # … und alles andere
var _fremd_om := Vector3.ZERO
var _formen := []
var _n := {}                           # Bild
var _stoff: StandardMaterial3D = null
var _tick := 0


func _init(wagen) -> void:
	w = wagen
	_stuetzen_neu()


func _stuetzen_neu() -> void:
	stuetzen = []
	for x in [STUETZE_X, -STUETZE_X]:
		for z in [-STUETZE_Z, STUETZE_Z]:
			stuetzen.append({"x": x, "z": z, "L": L_MIN, "L_v": 0.0, "n": 0.0, "fuss": Vector3.ZERO, "anker": null, "boden": false})
	fest = false


func zu() -> bool:
	"""alles eingepackt: der Wagen ist wie ohne Zelt"""
	return not auf and deichsel == 0.0 and klappen == 0.0 and beine == 0.0 and zelt == 0.0


func steht() -> bool:
	return auf and fest and zelt >= 1.0


func anteil() -> float:
	return (deichsel + klappen + beine + zelt + (1.0 if fest else 0.0)) / 5.0


func befehl(on: bool) -> void:
	if on != auf:
		_hebt_t = 0.0
	auf = on


func person(kg: float, x := 0.0) -> void:
	"""wer im Zelt liegt oder sitzt: kg an der Stelle x (m, + vorne, −1 … 1) der Liegefläche; 0 = niemand"""
	p_kg = maxf(0.0, kg)
	p_x = clampf(x, -1.0, 1.0)


func einpacken() -> void:
	"""sofort zu (neu hinstellen, neu bauen)"""
	auf = false
	deichsel = 0.0
	klappen = 0.0
	beine = 0.0
	zelt = 0.0
	p_kg = 0.0
	p_ist = 0.0
	_ruhig = 0.0
	_formen_weg()
	_stuetzen_neu()


# ---- geht es hier? -----------------------------------------------------------------------------------------------------------
func pruefen() -> String:
	""""" = es geht, sonst die Kennung des Grunds (GRUENDE)"""
	if w.hold:
		return "haelt"
	if w.gekippt or w.chassis == null:
		return "kippt"
	if absf(w.tempo) > 0.03 or absf(w.fig_v) > 0.03 or w._om().length() > 0.15:
		return "faehrt"
	if bool(w.get("mitfahren")) if w.get("mitfahren") != null else false:
		return "faehrt_mit"
	if not w.feststell:
		return "bremse"
	if not w.deckel_frei():
		return "gepaeck"
	if w.deckel_offen:
		return "deckel"
	var l := _lage()
	if l.is_empty() or absf(float(l["quer"])) > HANG_MAX or absf(float(l["laengs"])) > HANG_MAX:
		return "steil"
	for s in stuetzen:
		var b = w._boden_unter(_ort(l, s, 0.0), 0.75)
		if b == null:
			return "boden"
		var L := _soll_h(l, s) - float(b)
		if L < L_MIN or L > L_MAX:
			return "boden"
	var q := PhysicsShapeQueryParameters3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(2.06, HOCH - 0.02, 0.62) * w.g
	q.shape = bs
	q.collision_mask = w.LAYER_GELAENDE
	q.exclude = [w.chassis.get_rid()]
	q.transform = Transform3D(l["bas"], ((l["m"] as Vector3) + Vector3(0, FLAECHE_H + 0.05 + HOCH * 0.5, 0)) * w.g)
	var st: PhysicsDirectSpaceState3D = PhysicsServer3D.space_get_direct_state(w.space_rid)
	if not st.intersect_shape(q, 1).is_empty():
		return "platz"
	return ""


func _lage() -> Dictionary:
	"""wo der Wagen waagrecht stünde: m = Boden unter der Mitte des Wagens (Höhe = Mitte der Räder), bas = Richtung, Neigung des Bodens"""
	var xf: Transform3D = w._xf()
	var f := Vector3(xf.basis.x.x, 0, xf.basis.x.z)
	if f.length() < 0.2 or w.raeder.size() < 2:
		return {}
	f = f.normalized()
	var re := f.cross(Vector3.UP)                      # to the right
	var pl := [null, null]
	for i in 2:
		pl[i] = w._boden_unter(w.raeder[i]["mitte"], 0.1)
		if pl[i] == null:
			return {}
	var mitte: Vector3 = (w.raeder[0]["mitte"] + w.raeder[1]["mitte"]) * 0.5
	mitte.y = (float(pl[0]) + float(pl[1])) * 0.5
	var ax: float = w._rad_x()[0]
	var m := mitte - f * ax
	var v = w._boden_unter(m + f * STUETZE_X, 0.75)
	var h = w._boden_unter(m - f * STUETZE_X, 0.75)
	if v == null or h == null:
		return {}
	var quer := rad_to_deg(atan2(float(pl[1]) - float(pl[0]), float(w.bp["spur"])))      # + = right side higher
	# leaning across the slope the upper wheel would push its side up: so far up that it hardly carries any more
	var heb := tan(deg_to_rad(minf(absf(quer), QUER_AUS))) * float(w.bp["spur"]) * 0.5
	return {"m": m, "f": f, "re": re, "heben": heb, "bas": Basis(f, Vector3.UP, re), "quer": quer,
			"laengs": rad_to_deg(atan2(float(v) - float(h), 2.0 * STUETZE_X)), "roll": signf(quer) * maxf(0.0, absf(quer) - QUER_AUS)}


func _ort(l: Dictionary, s: Dictionary, h: float) -> Vector3:
	return (l["m"] as Vector3) + (l["f"] as Vector3) * float(s["x"]) + (l["re"] as Vector3) * float(s["z"]) + Vector3(0, h, 0)


func _soll_h(l: Dictionary, s: Dictionary) -> float:
	"""so hoch (Welt) soll das Gelenk dieser Stütze stehen"""
	return (l["m"] as Vector3).y + FLAECHE_H - STUETZE_UNTER + HEBEN + float(l["heben"]) + float(s["z"]) * tan(deg_to_rad(float(l["roll"])))


# ---- Masse ---------------------------------------------------------------------------------------------------------------------
func masse_teile() -> Array:
	"""was sich gegenüber dem Wagen ohne Zelt verschiebt: dieselbe Masse am alten Ort weg (−) und am neuen dazu"""
	var out := []
	if deichsel >= 1.0:
		var alt: Vector3 = (w.kup_lokal() + Vector3(w.LAENGE * 0.5, w.h_lokal(w.DEICHSEL_H), 0)) * 0.5
		out.append([-w.M_DEICHSEL, alt, Vector3(w.DEICHSEL_L, 0.05, 0.05)])
		out.append([w.M_DEICHSEL, Vector3(0.05, w.h_lokal(0.585), 0), Vector3(0.8, 0.05, 0.05)])
	if klappen >= 1.0:
		var mz := minf(M_ZELT, float(w.bp["masse"]) * 0.5)
		out.append([-mz, Vector3(0, w.h_lokal(0.45), 0), Vector3(w.LAENGE, 0.34, w.BREITE)])
		for s in [-1.0, 1.0]:
			out.append([mz * 0.38, Vector3(s * 0.8, w.h_lokal(FLAECHE_H - 0.03), 0), Vector3(KLAPPE, 0.05, w.BREITE)])
		out.append([mz * 0.24, Vector3(0, w.h_lokal(FLAECHE_H + HOCH * 0.5), 0), Vector3(1.9, HOCH, w.BREITE)])
	return out


# ---- Schritt -------------------------------------------------------------------------------------------------------------------
func schritt(dt: float) -> void:
	if zu():
		return
	_tick += 1
	if auf:
		_auf_step(dt)
	else:
		_ab_step(dt)
	if beine >= 1.0:
		_stuetzen_step(dt)
	else:
		_v_alt = Vector3.INF
		_fremd_v = Vector3.ZERO
		_fremd_om = Vector3.ZERO
		_eigen_v = Vector3.ZERO
		_eigen_om = Vector3.ZERO
		for s in stuetzen:
			s["n"] = 0.0
	p_ist = move_toward(p_ist, p_kg if klappen >= 1.0 else 0.0, 200.0 * dt)      # (nobody lies down in one step)
	p_xi = move_toward(p_xi, p_x, 2.0 * dt) if p_ist > 0.0 else p_x
	if p_ist > 0.0:
		var xf: Transform3D = w._xf()
		w._kraft(Vector3(0, -p_ist * w._g(), 0), xf.basis * Vector3(p_xi, w.h_lokal(FLAECHE_H + 0.12), 0))
	if _tick % 2 == 0:
		bild()


func _auf_step(dt: float) -> void:
	if w.angekuppelt:
		w.loslassen()                                  # (the front goes down on its skids, the discs hold)
		_ruhig = 0.0
	if deichsel == 0.0 and _ruhig < 0.4:
		# (lying on its skids he always trembles a little: only a real movement starts the wait again)
		_ruhig = _ruhig + dt if w._v().length() < 0.06 and w._om().length() < 0.15 else 0.0
		return
	if deichsel < 1.0:
		deichsel = minf(1.0, deichsel + dt / float(ZEIT["deichsel"]))
		if deichsel >= 1.0:
			_umbau()
		return
	if klappen < 1.0:
		klappen = minf(1.0, klappen + dt / float(ZEIT["klappen"]))
		if klappen >= 1.0:
			_umbau()
		return
	if beine < 1.0:
		beine = minf(1.0, beine + dt / float(ZEIT["beine"]))
		return
	if not fest:
		_setzen(dt)
		return
	zelt = minf(1.0, zelt + dt / float(ZEIT["zelt"]))


func _ab_step(dt: float) -> void:
	p_kg = 0.0
	if zelt > 0.0:
		zelt = maxf(0.0, zelt - dt / float(ZEIT["zelt"]))
		return
	if beine >= 1.0:
		fest = false
		var alle := true
		for s in stuetzen:
			s["anker"] = null
			var v := HUB_V if float(s["n"]) > 1.0 else LEER_V
			var neu := move_toward(float(s["L"]), L_MIN, v * dt)
			s["L_v"] = (neu - float(s["L"])) / dt
			s["L"] = neu
			alle = alle and neu <= L_MIN and float(s["n"]) < 1.0
		_hebt_t += dt
		if not alle and _hebt_t < 8.0:
			return
		_hebt_t = 0.0
	if beine > 0.0:
		beine = maxf(0.0, beine - dt / float(ZEIT["beine"]))
		return
	if klappen > 0.0:
		if klappen >= 1.0:
			klappen = 0.999
			_umbau()
		klappen = maxf(0.0, klappen - dt / float(ZEIT["klappen"]))
		return
	if deichsel > 0.0:
		if deichsel >= 1.0:
			deichsel = 0.999
			_umbau()
		deichsel = maxf(0.0, deichsel - dt / float(ZEIT["deichsel"]))
		if deichsel == 0.0:
			_stuetzen_neu()
			_umbau()
			bild()


func _umbau() -> void:
	"""Masse und Kollisionsform zum Stand von jetzt"""
	w._massen()
	_formen_weg()
	if klappen >= 1.0:
		for s in [-1.0, 1.0]:
			var cs := CollisionShape3D.new()
			var b := BoxShape3D.new()
			b.size = Vector3(KLAPPE, 0.03, w.BREITE) * w.g
			cs.shape = b
			cs.position = Vector3(s * 0.75, w.h_lokal(FLAECHE_H - 0.015), 0) * w.g
			w.chassis.add_child(cs)
			_formen.append(cs)
	var dk = w.get("deichsel_form")
	if dk != null and is_instance_valid(dk):
		(dk as CollisionShape3D).disabled = deichsel > 0.0


func _formen_weg() -> void:
	for cs in _formen:
		if is_instance_valid(cs):
			cs.get_parent().remove_child(cs)
			cs.free()
	_formen = []


func _setzen(dt: float) -> void:
	"""die Stützen fahren aus, bis die Liegefläche waagrecht steht"""
	var l := _lage()
	if l.is_empty():
		return
	_hebt_t += dt
	var fertig := true
	for s in stuetzen:
		var b = w._boden_unter(_gelenk(s), 0.05)
		if b == null:
			continue
		var ziel := clampf(_soll_h(l, s) - float(b), L_MIN, L_MAX)
		var v := HUB_V if float(s["n"]) > 1.0 else LEER_V
		var neu := move_toward(float(s["L"]), ziel, v * dt)
		s["L_v"] = (neu - float(s["L"])) / dt
		s["L"] = neu
		fertig = fertig and absf(neu - ziel) < 0.002
	if (fertig and w._om().length() < 0.05) or _hebt_t > 10.0:
		_hebt_t = 0.0
		fest = true
		for s in stuetzen:
			s["L_v"] = 0.0


func _gelenk(s: Dictionary) -> Vector3:
	return w._xf() * Vector3(float(s["x"]), w.h_lokal(FLAECHE_H - STUETZE_UNTER), float(s["z"]))


func _stuetzen_step(dt: float) -> void:
	"""die Kräfte der vier Stützen, zusammen und implizit gelöst (Gauss-Seidel über die Geschwindigkeit am Ende des Schritts): senkrecht Feder mit
	Dämpfer, nur Druck; am Fuss waagrecht Haft-Anker bis μ · N. Was sonst auf den Wagen wirkt (Gewicht, Räder, Last), kommt aus der
	Beschleunigung, die er im letzten Schritt ohne die Stützen gehabt hätte. So stimmt die Ruhelage genau, und es zittert nichts."""
	var xf: Transform3D = w._xf()
	var B := xf.basis.orthonormalized()
	var c_w: Vector3 = xf * w.com_lokal
	var I: Vector3 = w.traegheit()
	var Ii := B * Basis.from_scale(Vector3(1.0 / I.x, 1.0 / I.y, 1.0 / I.z)) * B.transposed()
	var im: float = 1.0 / w.total_mass
	var v: Vector3 = w._v()
	var om: Vector3 = w._om()
	if _v_alt != Vector3.INF:
		var a := v - _v_alt - _eigen_v
		var b := om - _om_alt - _eigen_om
		if a.length() < 0.5 and b.length() < 2.0:          # (not after being put somewhere)
			_fremd_v = _fremd_v.lerp(a, 0.5)
			_fremd_om = _fremd_om.lerp(b, 0.5)
	_v_alt = v
	_om_alt = om
	var V := v + _fremd_v
	var W := om + _fremd_om
	var K := []
	for s in stuetzen:
		var o := _gelenk(s)
		var b = w._boden_unter(o, 0.05)
		s["n"] = 0.0
		s["boden"] = false
		if b == null:
			s["fuss"] = o - Vector3(0, float(s["L"]), 0)
			s["anker"] = null
			continue
		var d := o.y - float(b)
		s["fuss"] = o - Vector3(0, minf(float(s["L"]), d), 0)
		var e := float(s["L"]) - d
		if e < -0.01:
			s["anker"] = null
			continue
		var hier := Vector3(s["fuss"].x, 0, s["fuss"].z)
		if fest and s["anker"] == null:
			s["anker"] = hier
		var r: Vector3 = (s["fuss"] as Vector3) - c_w
		var ims := []
		for u in 3:
			var q := r.cross(ACHSEN[u])
			ims.append(im + q.dot(Ii * q))
		K.append({"s": s, "r": r, "e": e, "a": hier - (s["anker"] as Vector3) if fest else Vector3.ZERO, "im": ims, "F": Vector3.ZERO, "hier": hier})
	var kf := K_FUSS if fest else 0.0
	for it in 12:
		for c in K:
			var r: Vector3 = c["r"]
			var F: Vector3 = c["F"]
			var ims: Array = c["im"]
			var vp := V + W.cross(r)
			var rel := float(c["s"]["L_v"]) - vp.y
			var neu := F
			neu.y = maxf(0.0, F.y + (K_STUETZE * (float(c["e"]) + dt * rel) + C_STUETZE * rel - F.y) / (1.0 + float(ims[1]) * dt * (K_STUETZE * dt + C_STUETZE)))
			for u in [0, 2]:
				neu[u] = F[u] + (-kf * ((c["a"] as Vector3)[u] + dt * vp[u]) - C_FUSS * vp[u] - F[u]) / (1.0 + float(ims[u]) * dt * (kf * dt + C_FUSS))
			var h := Vector2(neu.x, neu.z).limit_length(MU_FUSS * neu.y)
			neu = Vector3(h.x, neu.y, h.y)
			var dF := neu - F
			V += dF * (im * dt)
			W += Ii * r.cross(dF) * dt
			c["F"] = neu
	_eigen_v = Vector3.ZERO
	_eigen_om = Vector3.ZERO
	for c in K:
		var F: Vector3 = c["F"]
		if F.y <= 0.0:
			c["s"]["anker"] = null
			continue
		c["s"]["n"] = F.y
		c["s"]["boden"] = true
		if fest and Vector2(F.x, F.z).length() > MU_FUSS * F.y * 0.999:
			c["s"]["anker"] = (c["hier"] as Vector3) + Vector3(F.x, 0, F.z) / K_FUSS      # it slides: the anchor is dragged along
		w._kraft(F, (c["s"]["fuss"] as Vector3) - xf.origin)
		_eigen_v += F * (im * dt)
		_eigen_om += Ii * (c["r"] as Vector3).cross(F) * dt


func traegt() -> bool:
	return beine >= 1.0 and stuetzen.any(func(s): return float(s["n"]) > 1.0)


func kippen(c_w: Vector3) -> void:
	"""Kipp-Reserve mit Stützen: Lot des Schwerpunkts (mit der Person) zum Rand der Fläche aus Rädern und Stützen, die am Boden stehen"""
	var pts := PackedVector2Array()
	var y := 0.0
	for r in w.raeder:
		if bool(r["kontakt"]):
			pts.append(Vector2(r["pc"].x, r["pc"].z))
			y += float(r["pc"].y)
	for s in stuetzen:
		if bool(s["boden"]):
			pts.append(Vector2(s["fuss"].x, s["fuss"].z))
			y += float(s["fuss"].y)
	y /= maxf(1.0, pts.size())
	var c := c_w
	if p_ist > 0.0:
		var pw: Vector3 = w._xf() * Vector3(p_xi, w.h_lokal(FLAECHE_H + 0.12), 0)
		c = (c_w * w.total_mass + pw * p_ist) / (w.total_mass + p_ist)
	var hull := Geometry2D.convex_hull(pts) if pts.size() >= 3 else pts
	var q := Vector2(c.x, c.z)
	var res := INF
	for i in hull.size() - 1:
		res = minf(res, q.distance_to(Geometry2D.get_closest_point_to_segment(q, hull[i], hull[i + 1])))
	if hull.size() < 4 or not Geometry2D.is_point_in_polygon(q, hull):
		res = -res if res != INF else -0.1
	w.stuetz = hull
	w.lot = Vector3(c.x, y, c.z)
	w.kipp_reserve = res
	w.kipp_winkel = rad_to_deg(atan2(res, maxf(0.05, c.y - y)))
	w.kipp_warnung = not w.hold and w.kipp_winkel < w.KIPP_WARNUNG


# ---- Bild ----------------------------------------------------------------------------------------------------------------------
func bauen(deckel: Node3D, rumpf: Node3D) -> void:
	"""deckel: der Deckel des Wagens (Scharnier links); alles, was daran hängt, geht mit ihm auf"""
	_n = {}
	_formen = []
	var alu: Material = w._mat(Color(0.62, 0.64, 0.66), 0.4, 0.5)
	var dunkel: Material = w._mat(Color(0.12, 0.13, 0.13))
	var platte: Material = w._mat(Color(0.28, 0.31, 0.25))
	var mitte := Node3D.new()
	mitte.name = "zelt_mitte"
	mitte.position = Vector3(0, 0.02, w.BREITE * 0.5)
	deckel.add_child(mitte)
	for s in [1.0, -1.0]:
		var k := Node3D.new()
		k.name = "klappe_v" if s > 0.0 else "klappe_h"
		k.position = Vector3(s * w.LAENGE * 0.5, 0, 0)
		mitte.add_child(k)
		w._kasten(k, Vector3(KLAPPE - 0.004, DICKE * 0.6, 0.53), Vector3(s * KLAPPE * 0.5, -DICKE * 0.5, 0), platte)
		for z in [-1.0, 1.0]:                              # frame of the flap
			w._kasten(k, Vector3(KLAPPE - 0.004, DICKE, 0.014), Vector3(s * KLAPPE * 0.5, -DICKE * 0.5, z * 0.262), alu)
		for x in [0.012, KLAPPE - 0.01]:
			w._kasten(k, Vector3(0.016, DICKE, 0.52), Vector3(s * x, -DICKE * 0.5, 0), alu)
		_n["k%d" % int(s)] = k
	# the legs: four tubes that slide into each other (unit cylinders, stretched every step)
	for i in 4:
		var teile := []
		for j in 3:
			var c := CylinderMesh.new()
			c.top_radius = 0.0115 - 0.0022 * j
			c.bottom_radius = c.top_radius
			c.height = 1.0
			c.radial_segments = 10
			c.rings = 1
			teile.append(w._mi(rumpf, c, Transform3D(), alu if j != 1 else w._mat(Color(0.35, 0.36, 0.38), 0.4, 0.5)))
		var fu := CylinderMesh.new()
		fu.top_radius = 0.016
		fu.bottom_radius = 0.034
		fu.height = 0.014
		fu.radial_segments = 14
		teile.append(w._mi(rumpf, fu, Transform3D(), dunkel))
		_n["b%d" % i] = teile
	# drawbar (a node of the wagon, see EINBAU4)
	_zelt_bauen(mitte)
	bild()


static func hoehe(x: float) -> float:
	"""Höhe des Zelts über der Liegefläche"""
	var a := absf(x)
	var i: float = BOEGEN[2]
	var e: float = BOEGEN[3]
	if a > e:
		var q := (a - e) / (1.0 - e)
		return HOCH_ENDE * sqrt(maxf(0.0, 1.0 - q * q))
	if a < i:
		return HOCH - 0.012 * cos(PI * 0.5 * a / i)        # the cloth sags a little between the poles
	var t := (a - i) / (e - i)
	return lerpf(HOCH, HOCH_ENDE, t * t) - 0.012 * sin(PI * t)


static func punkt(x: float, v: float) -> Vector3:
	"""v = 0 rechts unten … 1 links unten"""
	var a := v * PI
	var c := cos(a)
	var e := smoothstep(0.72, 1.0, absf(x))
	var breit := 0.298 - 0.03 * e
	return Vector3(x, hoehe(x) * pow(maxf(0.0, sin(a)), lerpf(0.72, 0.9, e)), breit * signf(c) * pow(absf(c), 0.62))


func _zelt_bauen(mitte: Node3D) -> void:
	var z := Node3D.new()
	z.name = "zelt"
	mitte.add_child(z)
	_n["zelt"] = z
	var lite: bool = w.vereinfacht
	var xs := []
	for t in [[-1.0, -0.72, 9], [-0.72, -0.36, 7], [-0.36, -TUER, 1], [-TUER, TUER, 12], [TUER, 0.36, 1], [0.36, 0.72, 7], [0.72, 1.0, 9]]:
		if lite:
			t[2] = ceili(int(t[2]) / 2.0)
		for i in int(t[2]):
			xs.append(lerpf(t[0], t[1], float(i) / float(t[2])))
	xs.append(1.0)
	for i in xs.size():                                    # closer together at the round ends
		if absf(xs[i]) > 0.72:
			xs[i] = signf(xs[i]) * (0.72 + 0.28 * sin((absf(xs[i]) - 0.72) / 0.28 * PI * 0.5))
	var nv := 16 if lite else 40
	var tv := 6.0 / 16.0                                   # the door goes up to here
	var aussen := SurfaceTool.new()
	var netz := SurfaceTool.new()
	aussen.begin(Mesh.PRIMITIVE_TRIANGLES)
	netz.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in xs.size() - 1:
		for j in nv:
			var v0 := float(j) / nv
			var v1 := float(j + 1) / nv
			var xm: float = (xs[i] + xs[i + 1]) * 0.5
			var vm := (v0 + v1) * 0.5
			var tuer := absf(xm) < TUER and vm < tv
			if tuer and vm < 0.30:
				continue                                       # the open lower part: one sees the bed
			var st := netz if tuer else aussen
			var rand := minf(vm, 1.0 - vm)
			var col := SAUM if rand < 0.05 else (STOFF_HELL if rand > 0.36 else STOFF)
			var e := [[xs[i], v0], [xs[i], v1], [xs[i + 1], v1], [xs[i], v0], [xs[i + 1], v1], [xs[i + 1], v0]]
			for q in e:
				var p := punkt(q[0], q[1])
				st.set_color(col)
				st.set_normal(_normale(q[0], q[1]))
				st.add_vertex(p)
	_stoff = StandardMaterial3D.new()
	_stoff.vertex_color_use_as_albedo = true
	_stoff.vertex_color_is_srgb = true
	_stoff.roughness = 0.9
	_stoff.cull_mode = BaseMaterial3D.CULL_DISABLED
	_stoff.emission = Color("#ff9a45")
	w._mi(z, aussen.commit(), Transform3D(), _stoff)
	var nm := StandardMaterial3D.new()
	nm.albedo_color = Color(0.10, 0.11, 0.11, 0.45)
	nm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	nm.cull_mode = BaseMaterial3D.CULL_DISABLED
	w._mi(z, netz.commit(), Transform3D(), nm)
	# the poles in their sleeves, the piping of the door, the ridge
	var stange: Material = w._mat(Color(0.20, 0.21, 0.22), 0.5, 0.3)
	var seg := 14 if lite else 28
	for x in BOEGEN:
		var pts := []
		for i in seg + 1:
			var p := punkt(x, float(i) / seg)
			pts.append(p + _normale(x, clampf(float(i) / seg, 0.01, 0.99)) * 0.006)
		_schnur(z, pts, 0.007, stange)
	var rand_m: Material = w._mat(Color("#2f3436"))
	var tp := []
	for i in 9:
		tp.append(punkt(-TUER, 0.02 + (tv - 0.02) * i / 8.0) + Vector3(0, 0, 0.003))
	for i in range(1, 12):
		tp.append(punkt(-TUER + 2.0 * TUER * i / 12.0, tv) + Vector3(0, 0.003, 0.003))
	for i in 9:
		tp.append(punkt(TUER, tv - (tv - 0.02) * i / 8.0) + Vector3(0, 0, 0.003))
	_schnur(z, tp, 0.0045, rand_m)
	var np := []
	for i in 13:
		np.append(punkt(-TUER + 2.0 * TUER * i / 12.0, 0.30))
	_schnur(z, np, 0.0035, rand_m)
	var rolle := []                                        # the door, rolled up above the entrance, two straps
	for i in 13:
		rolle.append(punkt(-TUER * 0.94 + 1.88 * TUER * i / 12.0, tv + 0.012) + Vector3(0, 0.022, 0.026))
	_schnur(z, rolle, 0.026, w._mat(STOFF.darkened(0.12), 0.95))
	for x in [-0.18, 0.18]:
		var t := TorusMesh.new()
		t.inner_radius = 0.024
		t.outer_radius = 0.031
		t.rings = 14
		t.ring_segments = 6
		w._mi(z, t, Transform3D(Basis(Vector3.BACK, PI * 0.5), punkt(x, tv + 0.012) + Vector3(0, 0.022, 0.026)), rand_m)
	# bed: mat, sleeping bag, pillow
	w._kasten(z, Vector3(1.86, 0.035, 0.50), Vector3(0, 0.018, 0), w._mat(Color("#54606b"), 0.95))
	var sb := CapsuleMesh.new()
	sb.radius = 0.5
	sb.height = 2.0
	sb.radial_segments = 20
	sb.rings = 6
	w._mi(z, sb, Transform3D(Basis(Vector3.BACK, PI * 0.5).scaled(Vector3(1, 1, 1)) * Basis.from_scale(Vector3(0.20, 0.72, 0.42)), Vector3(-0.12, 0.10, 0)), w._mat(Color("#2f5d7c"), 0.9))
	var ki := SphereMesh.new()
	ki.radius = 0.5
	ki.height = 1.0
	ki.radial_segments = 16
	ki.rings = 8
	w._mi(z, ki, Transform3D(Basis.from_scale(Vector3(0.26, 0.11, 0.38)), Vector3(0.74, 0.08, 0)), w._mat(Color("#d8d3c6"), 0.95))


static func _normale(x: float, v: float) -> Vector3:
	var x0 := clampf(x, -0.985, 0.985)
	var v0 := clampf(v, 0.02, 0.98)
	var a := punkt(x0 + 0.01, v0) - punkt(x0 - 0.01, v0)
	var b := punkt(x0, v0 + 0.01) - punkt(x0, v0 - 0.01)
	var n := a.cross(b).normalized()
	return n if n.dot(Vector3(0, 0.3, 0) + punkt(x0, v0)) > 0.0 else -n


func _schnur(par: Node3D, pts: Array, r: float, mat: Material) -> void:
	"""ein Rohr durch die Punkte"""
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ns := 6 if w.vereinfacht else 8
	var ringe := []
	var quer := Vector3.ZERO
	for i in pts.size():
		var t: Vector3 = ((pts[mini(i + 1, pts.size() - 1)] as Vector3) - (pts[maxi(i - 1, 0)] as Vector3)).normalized()
		if quer == Vector3.ZERO:
			quer = t.cross(Vector3.RIGHT if absf(t.x) < 0.8 else Vector3.UP)
		quer = (quer - t * quer.dot(t)).normalized()
		var b := t.cross(quer)
		var ring := []
		for k in ns:
			var a := TAU * k / ns
			ring.append(quer * cos(a) + b * sin(a))
		ringe.append(ring)
	for i in pts.size() - 1:
		for k in ns:
			var k2 := (k + 1) % ns
			for q in [[i, k], [i, k2], [i + 1, k2], [i, k], [i + 1, k2], [i + 1, k]]:
				var n: Vector3 = ringe[q[0]][q[1]]
				st.set_normal(n)
				st.add_vertex((pts[q[0]] as Vector3) + n * r)
	w._mi(par, st.commit(), Transform3D(), mat)


func bild() -> void:
	"""alles an seinen Platz"""
	if _n.is_empty() or not is_instance_valid(_n["zelt"]):
		return
	var k := smoothstep(0.0, 1.0, klappen)
	(_n["k1"] as Node3D).rotation.z = PI * (1.0 - k)
	(_n["k-1"] as Node3D).rotation.z = -PI * (1.0 - k)
	var z: Node3D = _n["zelt"]
	z.visible = zelt > 0.0
	if z.visible:                                          # first it is drawn out lengthwise, then the poles stand it up
		var l := smoothstep(0.0, 0.45, zelt)
		z.scale = Vector3(lerpf(0.18, 1.0, l), lerpf(0.06, 1.0, smoothstep(0.3, 1.0, zelt)), 1.0)
	var dk = w.get("deichsel_bild")
	if dk != null and is_instance_valid(dk):
		var s := smoothstep(0.0, 1.0, deichsel)
		var an := Vector3(w.LAENGE * 0.5 - 0.02, w.h_lokal(w.DEICHSEL_H), 0)
		var ku: Vector3 = w.kup_lokal() - an
		var win := atan2(ku.y, ku.x)
		# it goes level, its two parts slide into each other, then it lies under the lid
		var B := Basis.from_scale(Vector3(lerpf(1.0, 0.54, s), 1, 1)) * Basis(Vector3.BACK, -win * s)
		(dk as Node3D).transform = Transform3D(B, an + Vector3(-0.83 * s, -0.014 * s, 0) - B * an)
	_stuetzen_bild()


func _stuetzen_bild() -> void:
	var inv: Transform3D = w._xf().affine_inverse()
	var k := smoothstep(0.0, 1.0, klappen)
	for i in 4:
		var s: Dictionary = stuetzen[i]
		var sx := signf(float(s["x"]))
		var teile: Array = _n["b%d" % i]
		for t in teile:
			(t as MeshInstance3D).visible = not w.deckel_offen
		# the hinge moves with the flap; folded away the leg points back along the flap
		var arm: float = float(s["x"]) - sx * w.LAENGE * 0.5
		var wi := PI * (1.0 - k)
		var o := Vector3(sx * w.LAENGE * 0.5 + arm * cos(wi), w.h_lokal(FLAECHE_H) + absf(arm) * sin(wi) - STUETZE_UNTER * cos(wi), float(s["z"]))
		var ab: Vector3 = (inv.basis * Vector3.DOWN).normalized()
		var bg := smoothstep(0.0, 1.0, beine)
		var weg := Vector3(-sx * cos(wi), -sin(wi), 0)
		var r := ab
		if bg < 1.0:
			var a0 := atan2(weg.y, weg.x)
			var a1 := atan2(ab.y, ab.x)
			var a := a0 + wrapf(a1 - a0, -PI, PI) * bg
			if absf(wrapf(a1 - a0, -PI, PI)) > PI - 0.01:
				a = a0 + (PI * bg)
			r = Vector3(cos(a), sin(a), 0)
		var L := float(s["L"])
		if beine >= 1.0 and bool(s["boden"]):
			L = clampf(float(s["L"]), 0.05, (o - inv * (s["fuss"] as Vector3)).length())
		var yy := -r
		var xx := yy.cross(Vector3.BACK).normalized()
		var B := Basis(xx, yy, xx.cross(yy))
		var ende := 0.0
		for j in 3:                                        # upper, middle, lower tube
			var bis := minf(L, maxf(L_MIN, L * (j + 1) / 3.0)) if j < 2 else L
			var len := maxf(0.02, bis - ende + (0.02 if j > 0 else 0.0))
			(teile[j] as MeshInstance3D).transform = Transform3D(B * Basis.from_scale(Vector3(1, len, 1)), o + r * (bis - len * 0.5))
			ende = bis
		(teile[3] as MeshInstance3D).transform = Transform3D(B if beine < 1.0 else (inv.basis.orthonormalized()), o + r * (L - 0.009))


func leuchtet(on: bool) -> void:
	"""das Campinglicht scheint durch den Stoff"""
	if _stoff != null:
		_stoff.emission_enabled = on
		_stoff.emission_energy_multiplier = 0.55


func info() -> Dictionary:
	return {"auf": auf, "steht": steht(), "zu": zu(), "anteil": snappedf(anteil(), 0.01), "stuetzen_n": stuetzen.map(func(s): return snappedf(float(s["n"]), 1.0)),
			"stuetzen_m": stuetzen.map(func(s): return snappedf(float(s["L"]), 0.001)), "person_kg": p_kg, "person_x": p_x}
