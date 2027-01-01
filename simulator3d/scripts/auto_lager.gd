extends RefCounted
## Fahrzeuge (Nr. haeuser-3, Punkt 4): alle fertigen Netze an einem Ort. Jede Form entsteht je Stufe nur einmal und gilt für alle Farben
## (der Lack kommt aus dem Material). Stufe 0 sofort, mittel und nah in einem Hintergrund-Faden, eines aufs Mal.
## Formen parkiert: auto, kombi, b_auto, b_kombi, b_suv, b_van, b_traktor, b_wm|Länge|a oder i (b_ = Masse der Bibliothek, vorn = -z)
## Formen fahrend: f_auto, f_kombi, f_van, f_camper, f_traktor, f_toeff, f_mofa (Türen, Lampen, Räder einzeln)

const Netz = preload("res://scripts/auto_netz.gd")
const Pkw = preload("res://scripts/auto_pkw.gd")
const Gross = preload("res://scripts/auto_gross.gd")
const Traktor = preload("res://scripts/auto_traktor.gd")
const Toeff = preload("res://scripts/auto_toeff.gd")
const Mofa = preload("res://scripts/auto_mofa.gd")
## Räder fahrend: Form -> [[Teil, Radius, Mitte, lenkt], …]; x > 0 rechts. Die Mitte gilt in allen Stufen
const CAMPER_Z := -0.25                       # fahrzeuge.gd build_camper: z -3,63 … 3,12, das Modell steht um 0
const MASS_AUTO := Vector3(1.0, 1.068, 0.985)  # bib_objekte.gd _k_car «sedan»: 4,3 lang, 1,5 hoch

# Der Hauptfaden rechnet nie, solange der Hintergrund-Faden rechnet (warum: faden_sperre.gd)
const Sperre = preload("res://scripts/faden_sperre.gd")
const VORRAT := ["f_auto", "f_kombi", "f_van", "f_toeff", "f_mofa", "f_camper", "f_traktor"]

static var _vorrat := false
static var _lagen := {}                        # Form -> raeder()
static var _wartet: Array = []                 # Formen, deren leichte Fassung der Faden im Voraus baut
static var netze := {}                         # "Form#Stufe" -> {Teil: ArrayMesh}
static var gebaut := 0                         # Zähler (Test)
static var _faden := -1
static var _bau := {}
static var mit_faden: bool = not OS.has_feature("web") or OS.has_feature("threads")


static func raeder(form: String) -> Array:
	if not _lagen.has(form):
		Sperre.haupt("auto")
		_lagen[form] = _raeder(form)
	return _lagen[form]


static func vorrat() -> void:
	"""die leichten Fassungen der fahrenden Wagen im Hintergrund bauen, damit beim ersten Auto nichts ruckelt"""
	if _vorrat or not mit_faden:
		return
	_vorrat = true
	for f: String in VORRAT:
		raeder(f)
	for f: String in VORRAT:
		_wartet.append(f)


static func _raeder(form: String) -> Array:
	var out := []
	match form:
		"f_auto", "f_kombi":
			for t: Transform3D in Pkw.raeder():
				out.append(["rad", 0.33, t, t.origin.z < 0.0])
		"f_van":
			for t: Transform3D in Gross.van_raeder():
				out.append(["rad", 0.33, t, t.origin.z < 0.0])
		"f_camper":
			for t: Transform3D in Gross.wm_raeder(6.75, 0.91, 1.27):
				out.append(["rad", 0.38, t.translated(Vector3(0, 0, CAMPER_Z)), t.origin.z < 0.0])
		"f_traktor":
			for e in [["rad", 0.90, 0.75, 0.75], ["rad_v", 0.75, 0.42, -1.25]]:
				for s: float in [1.0, -1.0]:
					out.append([e[0], e[2], Transform3D(Basis(Vector3.UP, 0.0 if s > 0.0 else PI), Vector3(float(e[1]) * s, e[2], e[3])), float(e[3]) < 0.0])
		"f_toeff":
			for z: float in [-0.72, 0.72]:
				out.append(["rad_v" if z < 0.0 else "rad", 0.32, Transform3D(Basis(), Vector3(0, 0.32, z)), false])
		"f_mofa":
			for z: float in [-Mofa.RAD_Z, Mofa.RAD_Z]:
				out.append(["rad", Mofa.RAD_R, Transform3D(Basis(), Vector3(0, Mofa.RAD_R, z)), false])
	return out


static func rechne(form: String, stufe: int) -> Dictionary:
	"""Teil -> Netz (auto_netz.gd). Rührt keinen Knoten und kein gemeinsames Material an: darf im Faden laufen"""
	var out := {}
	match form:
		"auto", "kombi":
			out["haupt"] = Pkw.parkiert(stufe, Netz.LACK, form == "kombi")
		"b_auto", "b_kombi":
			out["haupt"] = Pkw.parkiert(stufe, Netz.LACK, form == "b_kombi", MASS_AUTO)
		"b_suv":
			out["haupt"] = Pkw.gelaende(stufe)
		"b_van":
			out["haupt"] = Gross.van_parkiert(stufe)
		"b_traktor":
			var h := Netz.new(stufe)
			var t := Traktor.bauen(stufe)
			for r: Array in Traktor.raeder(stufe):
				h.dazu(r[0], r[1])
			for k: String in t:
				if k != "licht":
					h.dazu(t[k])
			out = {"haupt": h, "licht": t["licht"]}
		"f_auto", "f_kombi":
			out = Pkw.auto(stufe, Netz.LACK, true, form == "f_kombi").teile
			out["rad"] = Pkw.rad(stufe)
		"f_van":
			out = Gross.lieferwagen(stufe, Netz.LACK, true).teile
			out["rad"] = Gross.van_rad(stufe)
		"f_camper":
			var t := Gross.wohnmobil(stufe, Netz.LACK, true)
			for k: String in t:
				out[k] = Netz.new(stufe)
				out[k].dazu(t[k], Transform3D(Basis(), Vector3(0, 0, CAMPER_Z)))
			out["rad"] = Gross.wm_rad(stufe)
		"f_traktor":
			out = Traktor.bauen(stufe)
			out["rad"] = Traktor.rad(stufe, 0.75, 0.45, 0.42, 18)
			out["rad_v"] = Traktor.rad(stufe, 0.42, 0.30, 0.22, 14)
		"f_toeff":
			out = Toeff.bauen(stufe)
			out["rad_v"] = Toeff.rad(stufe, 0.115, -1.0)
			out["rad"] = Toeff.rad(stufe, 0.145, -1.0)
		"f_mofa":
			out = Mofa.bauen(stufe)
			out["rad"] = Mofa.rad(stufe)
		_:
			var w := form.split("|")                                  # b_wm|7.2|i
			var q := {"integriert": w[2] == "i", "achse_v": 1.1, "achse_h": 1.3, "hoch": 3.1, "bib": true}
			var t := Gross.wohnmobil(stufe, Netz.LACK, false, float(w[1]), q)
			var h := Netz.new(stufe)
			var r := Gross.wm_rad(stufe)
			for l: Transform3D in Gross.wm_raeder(float(w[1]), 1.1, 1.3):
				h.dazu(r, l)
			for k: String in t:
				if k != "licht":
					h.dazu(t[k])
			out = {"haupt": h, "licht": t["licht"]}
	return out


static func _daten(form: String, stufe: int) -> Dictionary:
	var out := {}
	var t := rechne(form, stufe)
	for k: String in t:
		out[k] = t[k].daten()
	if not form.begins_with("f_"):                                # parkiert: dazu die Schneeschicht
		out["schnee"] = Netz.schnee_daten(out["haupt"])
	return out


static func _ablegen(form: String, stufe: int, d: Dictionary) -> Dictionary:
	"""parkiert: Blech und Scheiben getrennt (auf den Scheiben liegt kein Schnee); fahrend: je Teil ein Netz"""
	var out := {}
	for k: String in d:
		if form.begins_with("f_") or k != "haupt":
			out[k] = Netz.aus_daten(d[k])
		else:
			out["haupt"] = Netz.aus_daten(d[k], Color.WHITE, [0])
			if d[k][1] != null:
				out["glas"] = Netz.aus_daten(d[k], Color.WHITE, [1])
	netze["%s#%d" % [form, stufe]] = out
	gebaut += 1
	return out


static func hole(form: String, stufe: int, sofort := false) -> Variant:
	"""die Netze einer Form oder null, solange sie noch entstehen. Stufe 0 rechnet der Hauptfaden selbst, wenn der Faden frei ist;
	sofort = auf jeden Fall jetzt, auch wenn er dafür auf den Faden warten muss (beim Laden, Tests)"""
	var k := "%s#%d" % [form, stufe]
	_abholen()
	if netze.has(k):
		return netze[k]
	if sofort or (stufe == 0 and not Sperre.baut("auto")):
		ende()
		if netze.has(k):                                            # war gerade in Arbeit
			return netze[k]
		return _ablegen(form, stufe, _daten(form, stufe))
	if stufe > 0 and _faden < 0 and mit_faden:
		_los(form, stufe)
	return null


static func _los(form: String, stufe: int) -> void:
	_bau = {"form": form, "stufe": stufe}
	_faden = Sperre.los("auto", _im_faden)                        # -1: gerade rechnet ein Haus, später wieder


static func _im_faden() -> void:
	_bau["d"] = _daten(_bau["form"], _bau["stufe"])


static func takt() -> void:
	"""ist der Faden fertig, sein Ergebnis abholen; hat er nichts zu tun, der Vorrat"""
	_abholen()
	if _faden >= 0 or _wartet.is_empty():
		return
	var f: String = _wartet[0]
	if not netze.has(f + "#0"):
		_los(f, 0)
		if _faden < 0:
			return
	_wartet.pop_front()


static func _abholen() -> void:
	if _faden >= 0 and Sperre.fertig(_faden):
		ende()


static func ende() -> void:
	"""auf den Faden warten (Szene weg, Programm zu)"""
	if _faden < 0:
		return
	Sperre.warten(_faden)
	_faden = -1
	if _bau.has("d"):
		_ablegen(_bau["form"], _bau["stufe"], _bau["d"])
	_bau = {}
