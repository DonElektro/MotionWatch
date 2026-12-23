extends RefCounted
## Neue Spielfigur (Besitzer 22./23.12.2026): Gesicht, Haare, Kopfbedeckung, Bart, Brille, Kleider, Schuhe und Rucksack.
## Köpfe-Paket koepfe_v1.zip (werkzeuge/koepfe_paket.py) zusätzlich zum Menschen-Paket: Skelett und Bewegungen bleiben figur_mensch.gd.
##   * je Körper ein Netz-Satz (Haut, Augen, Wimpern, Brauen, Zähne, Kleider); Haare, Hüte, Brillen und Bärte gibt es nur einmal (am
##     Vorbild gerechnet), _netz() passt sie mit einer 3x4-Matrix («anpassung») an den Kopf an
##   * Gesichter (GESICHTER) und Regler (Nase, Kinn, Wangen, Augen) werden beim Bauen ins Netz gerechnet, danach kosten sie nichts
##   * unter der Kopfbedeckung drückt der Shader das Haar flach (kopf_haar.gdshader): keine eigenen Haarnetze je Hut
## Nur für die eigene Figur (look «figur», Felder: erkunden_figur.gd); alle anderen Menschen bleiben wie bisher. Blinzeln, Blick und
## Mimik (Blend Shapes): takt() / mimik().

const RUHE_LAECHELN := 0.16                  # in Ruhe freundlich, nicht streng
# zwei Fassungen mit gleicher Auswahl: fein (PC) und einfach (Web, Handy, Lite; werkzeuge/koepfe_leicht.gd). [Datei, Grösse, SHA-256]:
# koepfe_ins_paket.sh und das Nachladen prüfen damit; nach jedem Bau nachführen (werkzeuge/koepfe_ins_paket.sh --eintragen)
const PAKET_FEIN := ["koepfe_v1.zip", 47779363, "01db7d550981fdb9488e8e47ed388b8543245b24088b29b64a758fbb32c5f871"]
const PAKET_EINFACH := ["koepfe_leicht_v1.zip", 17870984, "50131a259f33dcd7c768388ffa66d00e55adede4b442b9fbc423a764eeccc53c"]
const PAKETE := {"fein": PAKET_FEIN, "einfach": PAKET_EINFACH}
const PAKET_URL := "https://raw.githubusercontent.com/DonElektro/MotionWatch/main/simulator3d/pakete/"
const AUGEN := {"f": Color(0.30, 0.40, 0.33), "m": Color(0.34, 0.24, 0.15)}
# Stoffe: Bild, Kachel (m), Relief (m), Rauheit, Glanz, Flaum, Art, Metall, Farbe ("" = gewählte Farbe, "2" = zweite, sonst fest)
const STOFFE := {
	"strick": ["strick", Vector2(0.0072, 0.0062), 0.0016, 1.0, 0.12, 0.55, 1, 0.0, ""],
	"rippe": ["rippe", Vector2(0.0105, 0.0062), 0.0022, 1.0, 0.12, 0.55, 0, 0.0, ""],
	"canvas": ["canvas", Vector2(0.0125, 0.0125), 0.00035, 0.96, 0.18, 0.12, 0, 0.0, ""],
	"stoff": ["canvas", Vector2(0.0125, 0.0125), 0.00035, 0.96, 0.18, 0.12, 0, 0.0, ""],
	"filz": ["filz", Vector2(0.018, 0.018), 0.0004, 1.0, 0.10, 0.35, 0, 0.0, ""],
	"filzkrempe": ["filz", Vector2(0.018, 0.018), 0.0004, 1.0, 0.10, 0.35, 0, 0.0, ""],
	"stirnband": ["rippe", Vector2(0.0105, 0.0062), 0.0016, 1.0, 0.12, 0.45, 0, 0.0, ""],
	"kordel": ["canvas", Vector2(0.004, 0.004), 0.0005, 0.9, 0.2, 0.1, 0, 0.0, "2"],
	"feder": ["rippe", Vector2(0.0016, 0.004), 0.0004, 0.8, 0.25, 0.2, 0, 0.0, "d9d2c0"],
	"brille": ["filz", Vector2(0.02, 0.02), 0.0, 0.30, 0.5, 0.0, 0, 0.0, "2a1c14"],
	"brille_metall": ["filz", Vector2(0.02, 0.02), 0.0, 0.28, 0.6, 0.0, 0, 0.85, "8f8a80"],
	"krempe": ["canvas", Vector2(0.0125, 0.0125), 0.00035, 0.96, 0.18, 0.12, 2, 0.0, ""],
	"cap": ["canvas", Vector2(0.0125, 0.0125), 0.00030, 0.95, 0.18, 0.12, 3, 0.0, ""],
	"schirm": ["canvas", Vector2(0.0125, 0.0125), 0.00030, 0.95, 0.18, 0.12, 4, 0.0, ""],
	"naht": ["filz", Vector2(0.02, 0.02), 0.0001, 0.9, 0.2, 0.0, 0, 0.0, "2"],
	"leder": ["leder", Vector2(0.03, 0.03), 0.0005, 0.55, 0.45, 0.0, 0, 0.0, "3a2417"],
	"schnur": ["canvas", Vector2(0.004, 0.004), 0.0005, 0.9, 0.2, 0.1, 0, 0.0, "4a3524"],
	"metall": ["filz", Vector2(0.02, 0.02), 0.00003, 0.32, 0.6, 0.0, 0, 0.9, "b9b4a6"],
	"kleid2": ["canvas", Vector2(0.010, 0.010), 0.0003, 0.9, 0.2, 0.05, 0, 0.0, "k2"],
	"tasche": ["canvas", Vector2(0.012, 0.012), 0.0003, 0.94, 0.18, 0.05, 0, 0.0, "h"],
	"reiss": ["rippe", Vector2(0.0060, 0.0030), 0.0008, 0.5, 0.45, 0.0, 0, 0.2, "1b1c1e"],
	"schuhleder": ["leder", Vector2(0.040, 0.040), 0.00025, 0.72, 0.32, 0.0, 0, 0.0, "s"],
	"futter": ["canvas", Vector2(0.008, 0.008), 0.0005, 0.95, 0.15, 0.1, 0, 0.0, "26272a"],
	"sohle": ["filz", Vector2(0.01, 0.01), 0.0002, 0.9, 0.2, 0.0, 0, 0.0, "17181a"],
	"schnuer": ["canvas", Vector2(0.004, 0.004), 0.0005, 0.85, 0.2, 0.1, 0, 0.0, "a8502a"],
	"socke": ["rippe", Vector2(0.008, 0.005), 0.0014, 1.0, 0.1, 0.4, 0, 0.0, "6d6f70"],
	"sack": ["ripstop", Vector2(0.010, 0.010), 0.0004, 0.82, 0.28, 0.05, 0, 0.0, "r"],
	"sack2": ["canvas", Vector2(0.010, 0.010), 0.0003, 0.85, 0.25, 0.05, 0, 0.0, "r2"],
	"gurtr": ["canvas", Vector2(0.007, 0.007), 0.0004, 0.8, 0.28, 0.05, 0, 0.0, "202225"],
	"polster": ["netz", Vector2(0.012, 0.012), 0.0006, 0.95, 0.15, 0.1, 0, 0.0, "2b2e31"],
	"netz": ["netz", Vector2(0.009, 0.009), 0.0008, 0.9, 0.2, 0.0, 5, 0.0, "17181a"],
	"flasche": ["filz", Vector2(0.02, 0.02), 0.0, 0.28, 0.6, 0.0, 0, 0.75, "3f7d8c"],
	"helm": ["filz", Vector2(0.004, 0.004), 0.0, 0.34, 0.5, 0.0, 0, 0.0, ""],
	"gummi": ["filz", Vector2(0.01, 0.01), 0.0001, 0.85, 0.3, 0.0, 0, 0.0, "1c1d1f"],
	"gurt": ["canvas", Vector2(0.008, 0.008), 0.0004, 0.85, 0.25, 0.05, 0, 0.0, "26282b"],
	"gurtband": ["canvas", Vector2(0.009, 0.009), 0.0004, 0.88, 0.2, 0.05, 0, 0.0, "2d3035"],
	"plastik": ["filz", Vector2(0.006, 0.006), 0.00004, 0.5, 0.45, 0.0, 0, 0.0, "2a2c30"],
	"linse": ["filz", Vector2(0.02, 0.02), 0.0, 0.08, 0.7, 0.0, 0, 0.0, "e8edf2"]}
# Farbe ab Werk je Kopfbedeckung (eigene Wahl: Feld «hutfarbe»)
const HUTFARBE := {"muetze": ["8c2f2b", "e9dfc8"], "hut": ["7d7150", "3a3120"], "cap": ["2c4a5e", "d8d2c0"], "helm": ["d9582b", "2a2c30"],
		"filzhut": ["4a4038", "2a1f18"], "stirnband": ["35506b", "e9dfc8"], "kapuze": ["", "26282b"]}
# acht Gesichter: Mischung der Formen im Paket (werkzeuge/koepfe_paket.py REGLER), 1 = wie gerechnet
const GESICHTER := {"1": {},
		"2": {"nase_breit": -0.4, "nase_spitz": 0.7, "wangen": 0.35, "augen_gross": 0.5, "kinn_breit": -0.4, "lippen": 0.3},
		"3": {"kinn_breit": 0.45, "kinn_lang": 0.25, "backen": 0.6, "nase_lang": 0.4, "augen_gross": -0.3, "wangen": -0.4},
		"4": {"nase_hoecker": 0.8, "nase_lang": 0.6, "wangen": -0.6, "backen": 0.5, "kopf_lang": 0.4, "mund_breit": 0.2},
		"5": {"wangen": 0.9, "nase_breit": 0.4, "kinn_breit": 0.4, "augen_weit": 0.4, "mund_breit": 0.3, "lippen": 0.2},
		"6": {"asien": 1.0, "augen_schraeg": 0.3, "wangen": 0.2},
		"7": {"afrika": 1.0, "lippen": 0.4, "backen": 0.3},
		"8": {"kopf_lang": 0.6, "kinn_lang": 0.4, "augen_schraeg": 0.5, "augen_weit": -0.3, "nase_spitz": 0.4, "mund_breit": -0.3, "lippen": 0.5}}
# die vier Regler (-1..1) auf den Formen
const REGLER := {"r_nase": {"nase_breit": 0.7, "nase_lang": 0.8}, "r_kinn": {"kinn_breit": 0.7, "kinn_lang": 0.8},
		"r_wangen": {"wangen": 0.8, "backen": 0.5}, "r_augen": {"augen_gross": 1.0}}
const VORBILD := {"f": "f_schlank", "m": "m_schlank"}
const UNTER := Color(0.62, 0.60, 0.55)          # Shirt unter der Weste
const OBEN := {"jacke": ["Jacke"], "regen": ["Regen"], "weste": ["Weste", "Pulli"], "pulli": ["Pulli"], "shirt": ["Shirt"]}

static var _pks := {}                        # Fassung -> geladenes Paket
static var _pk := {}                         # das Paket der Figur, die gerade gebaut wird
static var _versucht := {}
static var _shader := {}
static var laden_mode := ""                  # Tests: "" | "aus" (nie nachladen)
static var _prozent := 0                     # Fortschritt beim Nachladen
static var _geholt := {}                     # Fassung -> schon versucht (einmal pro Start)
static var test_kurz := false                # Tests / Bilder: Sommer-Shirt
static var test_ohne := false                 # Tests: als fehlten die Pakete
static var aus := false                      # Tests: der alte Kopf

var fig                                      # figur_mensch.gd
var netze := []                              # [MeshInstance3D] mit Mimik
var hut_art := ""
var haar_art := ""
var wahl := {}                                # Felder von erkunden_figur.gd
var ober := "jacke"
var _key := ""
var leicht := false                           # einfache Fassung
var kurz := false                             # Sommer: Shirt mit kurzen Ärmeln statt Jacke
var sack := false                             # Rucksack getragen
var _umriss := []
var _farbig := {"j": [], "h": []}             # Stoffe in der Farbe von Jacke / Hose (recolour)
var _auge: ShaderMaterial = null
var _haar_m: ShaderMaterial = null
var _haut_m: ShaderMaterial = null
var _t := 0.0
var _zu := 2.0                               # nächstes Blinzeln
var _bl := 0.0
var _blick := Vector2.ZERO
var _ziel := Vector2.ZERO
var _naechst := 1.0
var _vor := Vector3.ZERO                      # Blickrichtung des Kopfes im Knochen «Head»
var _lid := 0.0
var _red := 0.0                               # Uhr des Mundes beim Sprechen
var _mund := {}
var _fest := {}                              # von aussen gesetzte Mimik


static func pfad(fassung := "fein") -> String:
	if test_ohne:
		return ""
	var paket: String = PAKETE[fassung][0]
	var exe := OS.get_executable_path().get_base_dir()
	for p in [exe.path_join(paket), exe.path_join("figuren").path_join(paket), ProjectSettings.globalize_path("user://" + paket),
			ProjectSettings.globalize_path("res://").path_join("pakete").path_join(paket)]:
		if FileAccess.file_exists(p):
			return p
	return ""


static func fassung(main, w: Dictionary) -> String:
	"""«Darstellung der Figur»: fein / einfach; automatisch: einfach im Web, auf dem Handy, in Lite und bei Grafik «einfach»"""
	var s := str(w.get("stufe", ""))
	if s in PAKETE:
		return s
	if OS.has_feature("web") or OS.has_feature("mobile") or load("res://scripts/quality.gd").lite() or (main != null and str(main.get("quality")) == "simple"):
		return "einfach"
	return "fein"


static func waehlen(main, w: Dictionary) -> bool:
	"""das passende Paket bereit machen; fehlt es, tut es das andere (und das richtige wird nachgeladen, holen())"""
	var f := fassung(main, w)
	return laden(f) or laden("einfach" if f == "fein" else "fein")


static func holen(main, a, w: Dictionary) -> void:
	"""fehlt das passende Paket (Web, Update ohne Pakete): einmal pro Start von selbst laden, danach die Figur neu bauen"""
	var f := fassung(main, w)
	if aus or laden_mode == "aus" or pfad(f) != "" or _geholt.has(f) or int(PAKETE[f][1]) <= 0 or DisplayServer.get_name() == "headless":
		return
	var FP = load("res://scripts/figur_paket.gd")
	if FP._busy:                                                   # das Menschen-Paket lädt noch: später nochmals
		main.get_tree().create_timer(3.0).timeout.connect(func(): if is_instance_valid(a): holen(main, a, w))
		return
	_geholt[f] = true
	_prozent = 0
	FP.fetch(main, PAKETE[f][0], PAKET_URL + str(PAKETE[f][0]), PAKETE[f][1], PAKETE[f][2], "Figuren-Paket", func():
		if is_instance_valid(a) and not a.is_queued_for_deletion() and a.schoen_neu.is_valid():
			a.schoen_neu.call_deferred(), func(pz: int): _prozent = pz)


static func fehlt() -> String:
	"""für den Hinweis in «Figur gestalten»: "" = ein Paket ist da, "laedt" = wird geladen, "fehlt" = Laden ging nicht"""
	if pfad("fein") != "" or pfad("einfach") != "":
		return ""
	return "laedt" if load("res://scripts/figur_paket.gd")._busy or _geholt.is_empty() else "fehlt"


static func laden(fass := "fein") -> bool:
	if _pks.has(fass):
		_pk = _pks[fass]
		return true
	var p := pfad(fass)
	if p == "" or p == str(_versucht.get(fass, "")):
		return false
	_versucht[fass] = p
	var z := ZIPReader.new()
	if z.open(p) != OK:
		return false
	var man = JSON.parse_string(z.read_file("koepfe.json").get_string_from_utf8())
	if typeof(man) != TYPE_DICTIONARY:
		z.close()
		return false
	var bilder := {}
	for n in man["bilder"]:
		var im := Image.new()
		if im.load_webp_from_buffer(z.read_file(str(n) + ".webp")) != OK:
			z.close()
			return false
		if str(n) != "muster":
			im.generate_mipmaps()
		bilder[n] = ImageTexture.create_from_image(im)
	if not man.has("teile"):                                      # Paket des Probestücks
		z.close()
		return false
	_pk = {"man": man, "bilder": bilder, "pfad": p, "teile": {}, "bytes": {}, "netze": {}, "leicht": bool(man.get("leicht", false))}
	_pks[fass] = _pk
	z.close()
	return true


static func _teile(datei: String) -> Dictionary:
	"""die Netze einer GLB-Datei (erst beim ersten Gebrauch gelesen): Name -> [ArrayMesh, Skin]"""
	if _pk["teile"].has(datei):
		return _pk["teile"][datei]
	var out := {}
	if datei.ends_with(".bin"):
		out = _teile_leicht(_lesen(datei))
		_pk["teile"][datei] = out
		return out
	var n: Node = load("res://scripts/figur_paket.gd")._gen(_lesen(datei))
	if n != null:
		for m in n.find_children("*", "MeshInstance3D", true, false):
			out[str(m.name)] = [m.mesh, m.skin]
		n.free()
	_pk["teile"][datei] = out
	return out


static func _teile_leicht(b: PackedByteArray) -> Dictionary:
	"""einfache Fassung: Netze als Felder (werkzeuge/koepfe_leicht.gd)"""
	var out := {}
	var d = bytes_to_var(b)
	if typeof(d) != TYPE_DICTIONARY:
		return out
	var sk := Skin.new()
	for e in d.get("Haut", {}).get("s", []):
		if str(e[0]) != "":
			sk.add_named_bind(e[0], e[2])
		else:
			sk.add_bind(e[1], e[2])
	for nm in d:
		var x: Dictionary = d[nm]
		var m := ArrayMesh.new()
		var fo: Array[Array] = []
		for s in x["b"]:
			m.add_blend_shape(s[0])
			var a := []
			a.resize(Mesh.ARRAY_MAX)
			var p: PackedVector3Array = (x["a"][Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
			var n: PackedVector3Array = (x["a"][Mesh.ARRAY_NORMAL] as PackedVector3Array).duplicate()
			for i in range(p.size()):
				p[i] += s[1][i]
				n[i] += s[2][i]
			a[Mesh.ARRAY_VERTEX] = p
			a[Mesh.ARRAY_NORMAL] = n
			fo.append(a)
		m.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, x["a"], fo)
		var mt := StandardMaterial3D.new()
		mt.resource_name = x["m"]
		m.surface_set_material(0, mt)
		out[nm] = [m, sk]
	return out


static func _sh(n: String) -> Shader:
	"""Shader; einfache Fassung: dieselbe Datei mit EINFACH (weniger Bildzugriffe)"""
	var s: Shader = load("res://shaders/%s.gdshader" % n)
	if not bool(_pk.get("leicht", false)):
		return s
	if not _shader.has(n):
		var e := Shader.new()
		e.code = s.code.replace("shader_type spatial;", "shader_type spatial;\n#define EINFACH\n")
		_shader[n] = e
	return _shader[n]


static func _augen_ort(key: String) -> Vector3:
	return (_teile(str(_pk["man"]["koepfe"][key]["file"]))["Augen"][0] as Mesh).get_aabb().get_center()


static func _lesen(datei: String) -> PackedByteArray:
	var z := ZIPReader.new()
	if z.open(_pk["pfad"]) != OK:
		return PackedByteArray()
	var d := z.read_file(datei)
	z.close()
	return d


static func _bytes(datei: String) -> PackedByteArray:
	if not _pk["bytes"].has(datei):
		_pk["bytes"][datei] = _lesen(datei)
	return _pk["bytes"][datei]


static func _matrix(a: Array) -> Transform3D:
	"""3 x 4, zeilenweise"""
	return Transform3D(Basis(Vector3(a[0], a[4], a[8]), Vector3(a[1], a[5], a[9]), Vector3(a[2], a[6], a[10])), Vector3(a[3], a[7], a[11]))


static func form_werte(w: Dictionary) -> Dictionary:
	"""Gesicht + Regler -> {Form im Paket: Wert}"""
	var out := {}
	var g: Dictionary = GESICHTER.get(str(w.get("gesicht", "1")), {})
	for f in g:
		out[f] = float(g[f])
	for r in REGLER:
		var v := clampf(float(w.get(r, 0.0)), -1.0, 1.0)
		if absf(v) > 0.01:
			for f in REGLER[r]:
				out[f] = float(out.get(f, 0.0)) + v * float(REGLER[r][f])
	return out


static func _lage(s: String, key: String, werte: Dictionary) -> Transform3D:
	"""gemeinsames Teil (Vorbild s = f / m) -> Kopf key mit diesen Reglern"""
	var a := _matrix(_pk["man"]["koepfe"][key]["anpassung"][s])
	var lr: Dictionary = _pk["man"]["teile"][s].get("lage_regler", {})
	var d := PackedFloat32Array()
	d.resize(12)
	for f in werte:
		if lr.has(f):
			for i in range(12):
				d[i] += float(lr[f][i]) * float(werte[f])
	var m := _matrix([1.0 + d[0], d[1], d[2], d[3], d[4], 1.0 + d[5], d[6], d[7], d[8], d[9], 1.0 + d[10], d[11]])
	return a * m


static func _netz(datei: String, nm: String, reg_datei: String, reg: Dictionary, reg_k: float, werte: Dictionary, lage, fb: float) -> Mesh:
	"""ein Netz mit eingerechneten Reglern, angepasst an den Kopf; Orte für die Stoff- / Haar- / Haut-Shader in UV, UV2 (geteilt)"""
	var ck := "%s|%s|%s|%s" % [datei, nm, str(werte) if reg.has(nm) or lage != null else "", str(lage) if lage != null else ""]
	if _pk["netze"].has(ck):
		return _pk["netze"][ck]
	if _pk["netze"].size() > 160:
		_pk["netze"] = {}
	var q: ArrayMesh = _teile(datei)[nm][0]
	var out := ArrayMesh.new()
	var nb := q.get_blend_shape_count()
	for i in range(nb):
		out.add_blend_shape(q.get_blend_shape_name(i))
	out.blend_shape_mode = q.blend_shape_mode
	for si in range(q.get_surface_count()):
		var ar := q.surface_get_arrays(si)
		var bs: Array = q.surface_get_blend_shape_arrays(si) if nb > 0 and DisplayServer.get_name() != "headless" else []
		if bs.size() != nb:                                       # --headless gibt keine heraus: Formen ohne Wirkung (nur Tests)
			bs = []
			for i in range(nb):
				var leer := []
				leer.resize(Mesh.ARRAY_MAX)
				leer[Mesh.ARRAY_VERTEX] = (ar[Mesh.ARRAY_VERTEX] as PackedVector3Array).duplicate()
				leer[Mesh.ARRAY_NORMAL] = (ar[Mesh.ARRAY_NORMAL] as PackedVector3Array).duplicate()
				bs.append(leer)
		var mat: Material = q.surface_get_material(si)
		var mn := str(mat.resource_name) if mat != null else ""
		var P: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
		var N: PackedVector3Array = ar[Mesh.ARRAY_NORMAL]
		var bp := []
		for b in bs:
			bp.append([b[Mesh.ARRAY_VERTEX], b[Mesh.ARRAY_NORMAL]])
		var ruhe := P                                              # Ort vor der Anpassung (Haar: Ebene der Kopfbedeckung)
		if reg.has(nm):
			var roh := _bytes(reg_datei)
			P = P.duplicate()
			N = N.duplicate()
			for f in werte:
				var w := float(werte[f])
				if not reg[nm].has(f) or absf(w) < 0.005:
					continue
				var o := int(reg[nm][f][0])
				var c := int(reg[nm][f][1])
				var ix := roh.slice(o, o + c * 4).to_int32_array()
				var dv := roh.slice(o + c * 4, o + c * 28).to_float32_array()
				var j := 0
				for i in ix:
					var dp := Vector3(dv[j], dv[j + 1], dv[j + 2]) * (w * reg_k)
					P[i] += dp
					N[i] += Vector3(dv[j + 3], dv[j + 4], dv[j + 5]) * w
					for b in bp:
						b[0][i] += dp
					j += 6
			for i in range(N.size()):
				N[i] = N[i].normalized()
		if lage != null:
			var t: Transform3D = lage
			P = t * P
			var nt := Transform3D(t.basis.inverse().transposed(), Vector3.ZERO)
			N = nt * N
			for i in range(N.size()):
				N[i] = N[i].normalized()
			for b in bp:
				b[0] = t * (b[0] as PackedVector3Array)
		ar[Mesh.ARRAY_VERTEX] = P
		ar[Mesh.ARRAY_NORMAL] = N
		if mn in ["kopf_haar", "kopf_haut"]:
			var u2 := PackedVector2Array()
			u2.resize(P.size())
			var von := ruhe if mn == "kopf_haar" else P
			for i in range(P.size()):
				u2[i] = Vector2(von[i].y, von[i].z)
			ar[Mesh.ARRAY_TEX_UV2] = u2
		elif mn in ["kleid", "kapuze"]:
			var u1 := PackedVector2Array()
			u1.resize(P.size())
			var u3: PackedVector2Array = ar[Mesh.ARRAY_TEX_UV2]
			for i in range(P.size()):
				u1[i] = Vector2(P[i].x, P[i].y) * fb
				u3[i].x = P[i].z * fb
			ar[Mesh.ARRAY_TEX_UV] = u1
			ar[Mesh.ARRAY_TEX_UV2] = u3
		var neu: Array[Array] = []
		for i in range(nb):
			var b: Array = bs[i]
			b[Mesh.ARRAY_VERTEX] = bp[i][0]
			b[Mesh.ARRAY_NORMAL] = bp[i][1]
			neu.append(b)
		out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, neu)
		out.surface_set_material(si, mat)
	_pk["netze"][ck] = out
	return out


static func kleider(key: String) -> bool:
	"""hat das Paket Kleider für diesen Körper?"""
	return not aus and (not _pk.is_empty() or laden()) and _pk["man"]["koepfe"].has(key) and bool(_pk["man"]["koepfe"][key].get("kleider", false))


static func haar_quelle(haar: String) -> String:
	for s in ["f", "m"]:
		if haar in _pk["man"]["teile"][s]["haare"]:
			return s
	return ""


static func gibt_es(key: String, haar: String, hut: String) -> bool:
	"""hat das Paket diesen Kopf mit dieser Frisur und Kopfbedeckung?"""
	if aus or (_pk.is_empty() and not laden() and not laden("einfach")) or not _pk["man"]["koepfe"].has(key):
		return false
	return (haar == "glatze" or haar_quelle(haar) != "") and (hut == "" or _pk["man"]["teile"]["m"]["huete"].has(hut))


func bauen(f, key: String, haar: String, hut: String, p: Dictionary, w := {}) -> void:
	fig = f
	hut_art = hut
	haar_art = haar
	wahl = w
	_key = key
	leicht = bool(_pk["leicht"])
	kurz = bool(p.get("short_sleeves", false)) or test_kurz
	ober = str(w.get("oben", ""))
	if not OBEN.has(ober):
		ober = "shirt" if kurz else "jacke"                       # nach dem Wetter
	sack = bool((fig.a.look if fig.a.controlled else fig.a.npc_look).get("pack", false))
	var k: Dictionary = _pk["man"]["koepfe"][key]
	var t := _teile(str(k["file"]))
	var sk: Skin = t["Haut"][1]
	for i in range(sk.get_bind_count()):
		if sk.get_bind_name(i) == "Head" or (sk.get_bind_bone(i) >= 0 and fig.skel.get_bone_name(sk.get_bind_bone(i)) == "Head"):
			_vor = (sk.get_bind_pose(i).basis * Vector3(0, 0, 1)).normalized()
	var werte := form_werte(w)
	var fb := float(k["masse"][3])
	var reg: Dictionary = _pk["man"]["regler_netze"][k["teile"]]
	var anz: Array = OBEN[ober].duplicate()
	if ober == "weste" and kurz:
		anz = ["Weste", "Shirt"]
	anz.append("Kurz" if str(w.get("hose_art", "")) == "kurz" else "Hose")
	for n in t:
		var nm := str(n)
		if nm.begins_with("Kleid_"):
			var kl := nm.trim_prefix("Kleid_")
			var teil := kl.get_slice("_", 0)
			if teil == "Sack":
				if not sack:
					continue
			elif teil != "Schuh" and not teil in anz:
				continue
			if kl == "Regen_Haube" and hut == "kapuze":
				continue
			if kl == "Schuh_Socken" and "Kurz" in anz:
				continue
		_rein(nm, _netz(str(k["file"]), nm, str(k["regler_file"]), reg, float(k["massstab"]), werte, null, fb), sk, k, p)
		if nm == "Brauen" and str(w.get("brauen", "")) == "kraeftig":
			var m2 := _rein("Brauen_2", _netz(str(k["file"]), nm, str(k["regler_file"]), reg, float(k["massstab"]), werte, null, fb), sk, k, p)
			m2.position = Vector3(0, 0.0022, 0.0002)
	# gemeinsame Teile
	var gt := []                                                    # [Vorbild, Anfang des Namens]
	var hq := haar_quelle(haar)
	if hq != "":
		gt.append([hq, "Haar_" + haar])
	if hut != "":
		gt.append(["m", "Hut_" + hut + "_"])
	if str(w.get("brille", "")) != "":
		gt.append(["m", "Brille_" + str(w["brille"]) + "_"])
	if bool(w.get("bart", false)) and str(w.get("bart_form", "voll")) != "stoppeln":
		gt.append(["m", "Bart_" + str(w.get("bart_form", "voll"))])
	for g in gt:
		var tm: Dictionary = _pk["man"]["teile"][g[0]]
		var lage := _lage(g[0], key, werte)
		if str(g[1]).begins_with("Hut_") and key != VORBILD["m"]:  # am Kopf des Mannes gerechnet: etwas weiter, damit er überall sitzt
			var mi: Vector3 = lage * _mitte_oben()
			lage = Transform3D(Basis.from_scale(Vector3.ONE * 1.03), mi - mi * 1.03) * lage
		for n in _teile(str(tm["file"])):
			var nm := str(n)
			if nm == g[1] or (str(g[1]).ends_with("_") and nm.begins_with(g[1])):
				_rein(nm, _netz(str(tm["file"]), nm, str(tm["regler_file"]), tm["regler"], 1.0, werte, lage, fb), sk, k, p)
	_setzen("laecheln", RUHE_LAECHELN)


static func _mitte_oben() -> Vector3:
	"""Mitte des Oberkopfs am Vorbild m"""
	return _augen_ort(VORBILD["m"]) + Vector3(0, 0.03, -0.075)


func _rein(nm: String, netz: Mesh, sk: Skin, k: Dictionary, p: Dictionary) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.name = nm
	m.mesh = netz
	fig.skel.add_child(m)
	m.skin = sk
	m.skeleton = NodePath("..")
	m.lod_bias = 100.0
	for si in range(netz.get_surface_count()):
		m.set_surface_override_material(si, _stoff(str(netz.surface_get_material(si).resource_name), nm, k, p))
	if nm in ["Wimpern", "Zaehne"] or nm.ends_with("_Glas"):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if netz.get_blend_shape_count() > 0:
		netze.append(m)
	_waerme(m, nm, p)
	if nm in ["Haut", "Kleid_Jacke", "Kleid_Regen", "Kleid_Weste", "Kleid_Pulli", "Kleid_Shirt", "Kleid_Shirt_Arme", "Kleid_Hose", "Kleid_Kurz", "Kleid_Schuh_Leder", "Kleid_Schuh_Sohle"]:
		_umriss.append(m)
	return m


func koerper() -> Array:
	"""die Netze, die den Umriss bestimmen (Kasten der Haltung, MoveEye-Rahmen)"""
	return _umriss


func _waerme(m: MeshInstance3D, nm: String, p: Dictionary) -> void:
	"""Zwilling fürs Wärmebild (Ebene 2): Haut warm, Haar und Kopfbedeckung kühler"""
	if nm in ["Wimpern", "Brauen", "Brauen_2", "Zaehne", "Kleid_Schuh_Haken", "Kleid_Schuh_Schnur"] or nm.ends_with("_Zip") or nm.ends_with("_Knoepfe") or nm.begins_with("Brille"):
		return
	var tw := MeshInstance3D.new()
	tw.name = "W_" + nm
	tw.mesh = m.mesh
	fig.skel.add_child(tw)
	tw.skin = m.skin
	tw.skeleton = NodePath("..")
	tw.layers = 2
	tw.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var temp := 34.5
	if nm.begins_with("Haar") or nm.begins_with("Bart"):
		temp = 30.0
	elif nm.begins_with("Hut"):
		temp = 27.0
	elif nm.begins_with("Kleid_Schuh"):
		temp = float(p.get("cloth_t", 26.0)) - 4.0
	elif nm.begins_with("Kleid_Sack"):
		temp = float(fig.a.main.ambient) + 3.0
	elif nm == "Kleid_Kurz_Beine":
		temp = 31.5
	elif nm.begins_with("Kleid_Hose") or nm.begins_with("Kleid_Kurz"):
		temp = float(p.get("cloth_t", 26.0)) - 1.0
	elif nm.begins_with("Kleid_") and nm != "Kleid_Shirt_Arme":
		temp = float(p.get("cloth_t", 26.0))
	elif nm == "Kleid_Shirt_Arme":
		temp = 32.0
	tw.material_override = fig.a.main.tmat_fixed(temp)


func _farbwahl(feld: String, sonst: Color) -> Color:
	var h := str(wahl.get(feld, ""))
	return Color.html(h) if h != "" else sonst


func _hut_ebene(von: Transform3D) -> Vector3:
	"""Rand der Kopfbedeckung (Vorbild m) nach einer Anpassung: hut.xy . (y, z) = hut.z"""
	var e: Array = _pk["man"]["teile"]["m"]["huete"][hut_art]["ebene"]
	var n: Vector3 = von.basis.inverse().transposed() * Vector3(e[0], e[1], e[2])
	var d := float(e[3]) + n.dot(von.origin)
	var l := Vector2(n.y, n.z).length()
	return Vector3(n.y / l, n.z / l, d / l)


func _stoff(mat: String, nm: String, k: Dictionary, p: Dictionary) -> Material:
	var b: Dictionary = _pk["bilder"]
	var haarc: Color = p.get("hair", Color(0.3, 0.2, 0.1))
	var hose := nm.begins_with("Kleid_Hose") or nm.begins_with("Kleid_Kurz")
	var s := ShaderMaterial.new()
	s.resource_name = mat
	match mat:
		"kopf_haut":
			s.shader = _sh("kopf_haut")
			s.set_shader_parameter("haut", p.get("skin", Color(0.85, 0.66, 0.55)))
			s.set_shader_parameter("haarfarbe", haarc)
			s.set_shader_parameter("bild", b["haut_" + str(k["haut"])])
			s.set_shader_parameter("hoehe", b["haut_" + str(k["haut"]) + "_h"])
			if nm == "Haut":
				if hut_art != "" and hut_art != "kapuze":
					s.set_shader_parameter("hut_druck", 0.0 if hut_art == "stirnband" else 0.014)
					s.set_shader_parameter("hut", _hut_ebene(_lage("m", _key, form_werte(wahl))))
				if bool(wahl.get("sommersprossen", false)):
					s.set_shader_parameter("sommer", b["sommer"])
					s.set_shader_parameter("sommer_kraft", 1.0)
				if bool(wahl.get("bart", false)):
					s.set_shader_parameter("stoppeln", {"stoppeln": 1.0, "voll": 1.5, "lang": 1.5}.get(str(wahl.get("bart_form", "voll")), 0.35))
				var m: Vector3 = _augen_ort(_key)
				s.set_shader_parameter("auge", Vector2(m.y, m.z))
				if haar_art in ["glatze", "kranz"]:
					s.set_shader_parameter("kahl", Vector3(m.y + (0.052 if haar_art == "kranz" else 0.034), m.z, 1.0 if haar_art == "glatze" else 0.0))
				_haut_m = s
		"kopf_haar":
			s.shader = _sh("kopf_haar")
			s.set_shader_parameter("farbe", haarc)
			s.set_shader_parameter("bild", b["straehne"])
			if hut_art != "":
				var hq := haar_quelle(haar_art)
				var an := Transform3D.IDENTITY if hq == "m" else _matrix(_pk["man"]["koepfe"][VORBILD[hq]]["anpassung"]["m"])
				s.set_shader_parameter("hut", _hut_ebene(an))
				s.set_shader_parameter("band", float(_pk["man"]["teile"]["m"]["huete"][hut_art]["band"]))
				if hut_art == "kapuze":
					var ag: Vector3 = _augen_ort(VORBILD[hq])
					s.set_shader_parameter("kapuze", Vector2(ag.y - 0.085, ag.z - 0.095))
			_haar_m = s
		"kopf_auge":
			s.shader = _sh("kopf_auge")
			s.set_shader_parameter("bild", b["auge"])
			s.set_shader_parameter("iris", _farbwahl("augen", AUGEN.get(str(k["teile"]), AUGEN["f"])))
			_auge = s
		"kopf_haerchen", "kopf_wimper", "kopf_mund":
			var m := StandardMaterial3D.new()
			m.resource_name = mat
			m.vertex_color_use_as_albedo = true
			m.cull_mode = BaseMaterial3D.CULL_DISABLED
			m.roughness = 0.6 if mat == "kopf_mund" else 0.8
			m.metallic_specular = 0.12 if mat == "kopf_mund" else 0.15
			m.albedo_color = haarc.lerp(p.get("skin", haarc), 0.16) if mat == "kopf_haerchen" else (Color(0.25, 0.17, 0.13) if mat == "kopf_wimper" else Color.WHITE)
			return m
		"glas", "sonnenglas":
			var gl := StandardMaterial3D.new()
			gl.resource_name = mat
			gl.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			gl.albedo_color = Color(0.9, 0.95, 1.0, 0.07) if mat == "glas" else Color(0.05, 0.045, 0.04, 0.90)
			gl.roughness = 0.05
			gl.metallic_specular = 0.7
			gl.cull_mode = BaseMaterial3D.CULL_DISABLED
			return gl
		"kleid", "kapuze":
			s.shader = _sh("kopf_kleid")
			s.set_shader_parameter("struktur", b["ripstop" if hose else "canvas"])
			s.set_shader_parameter("knitter", b["knitter"])
			var kn: Array = k.get("masse", [1.36, 0.49, 0.03])
			s.set_shader_parameter("masse", Vector4(kn[0], kn[1], kn[2], 1.0 if sack else 0.0))
			if ober == "regen" and (nm.begins_with("Kleid_Regen") or mat == "kapuze"):        # beschichteter Stoff: glatt, glänzt leicht
				s.set_shader_parameter("rauh", 0.42)
				s.set_shader_parameter("glanz", 0.5)
				s.set_shader_parameter("relief", 0.00008)
			if ober == "weste" and not hose and not nm.begins_with("Kleid_Weste") and mat != "kapuze":
				s.set_shader_parameter("farbe", UNTER)
				s.set_shader_parameter("farbe2", UNTER.darkened(0.2))
			elif mat == "kapuze" and str(wahl.get("hutfarbe", "")) != "":
				s.set_shader_parameter("farbe", _farbwahl("hutfarbe", UNTER))
				s.set_shader_parameter("farbe2", dunkler(_farbwahl("hutfarbe", UNTER)))
			else:
				_faerben(s, "h" if hose else "j", p.get("trousers" if hose else "jacket", Color(0.3, 0.3, 0.3)))
		_:
			var d: Array = STOFFE.get(mat, STOFFE["canvas"])
			var hf: Array = (HUTFARBE.get(hut_art, ["777777", "dddddd"]) as Array).duplicate()
			if str(wahl.get("hutfarbe", "")) != "":
				var hc := Color.html(str(wahl["hutfarbe"]))
				hf = [hc.to_html(false), str(hf[1]) if hut_art in ["muetze", "stirnband"] and hc.get_luminance() < 0.5 else dunkler(hc).to_html(false)]
			elif hf[0] == "":
				hf[0] = (p.get("jacket", Color(0.3, 0.3, 0.3)) as Color).to_html(false)
			s.shader = _sh("kopf_stoff")
			s.set_shader_parameter("struktur", b[d[0]])
			s.set_shader_parameter("muster", b["muster"])
			s.set_shader_parameter("kachel", d[1])
			s.set_shader_parameter("relief", d[2])
			s.set_shader_parameter("rauh", d[3])
			s.set_shader_parameter("glanz", d[4])
			s.set_shader_parameter("flaum", d[5])
			s.set_shader_parameter("art", d[6])
			s.set_shader_parameter("metall", d[7])
			if d[8] in ["k2", "h", "s", "r", "r2"]:
				var jc: Color = p.get("jacket", Color(0.3, 0.3, 0.3))
				var rc := _farbwahl("sackfarbe", jc.darkened(0.5).lerp(Color(0.2, 0.3, 0.2), 0.5))          # ab Werk wie actor.gd add_backpack
				if ober == "weste" and d[8] == "k2" and nm.begins_with("Kleid_Pulli") or nm.begins_with("Kleid_Shirt") and ober == "weste":
					s.set_shader_parameter("farbe", UNTER.darkened(0.12))
					return s
				match d[8]:
					"k2":
						_faerben(s, "h2" if hose else "j2", p.get("trousers", jc) if hose else jc)
					"h":
						_faerben(s, "h", p.get("trousers", jc))
					"s":
						s.set_shader_parameter("farbe", _farbwahl("schuhfarbe", (p.get("shoe", Color(0.35, 0.22, 0.12)) as Color).lerp(Color(0.33, 0.22, 0.13), 0.5)))
					"r":
						s.set_shader_parameter("farbe", rc.lightened(0.10))
					"r2":
						s.set_shader_parameter("farbe", rc.darkened(0.35))
				return s
			s.set_shader_parameter("farbe", Color.html(hf[0] if d[8] == "" else (hf[1] if d[8] == "2" else d[8])))
			s.set_shader_parameter("farbe2", Color.html(hf[1]))
			if mat == "linse":
				s.set_shader_parameter("leuchten", Color(1.0, 0.97, 0.9))
				s.set_shader_parameter("leucht_kraft", 0.35)
	return s


static func dunkler(c: Color) -> Color:
	"""zweite Farbe: dunkler; ist die Farbe schon sehr dunkel, etwas heller (sonst sieht man den Einsatz nicht)"""
	return c.lightened(0.10) if c.get_luminance() < 0.06 else c.darkened(0.45)


func _faerben(s: ShaderMaterial, art: String, c: Color) -> void:
	var g := art.left(1)
	_farbig[g].append([s, art])
	s.set_shader_parameter("farbe", dunkler(c) if art.length() > 1 else c)
	s.set_shader_parameter("farbe2", dunkler(c))


func recolour(jacke, hose) -> void:
	for x in [["j", jacke], ["h", hose]]:
		if x[1] == null:
			continue
		var l: Array = _farbig[x[0]]
		_farbig[x[0]] = []
		for e in l:
			_faerben(e[0], e[1], x[1])


# ---- Leben im Gesicht ------------------------------------------------------------------------------------------------
func mimik(form: String, wert: float) -> void:
	"""von aussen: laecheln, mund_auf, mund_rund, brauen_hoch, brauen_zu, blinzeln_l, blinzeln_r (0..1)"""
	_fest[form] = wert
	_setzen(form, wert)


func blick(v: Vector2) -> void:
	"""v: Blick zur Seite / nach oben; senkt sich der Kopf, schauen die Augen weiter geradeaus"""
	_blick = v
	if _auge == null:
		return
	var h := 0.0
	if _vor != Vector3.ZERO and fig._bi.has("Head"):
		var d: Vector3 = (fig.skel.global_transform.basis * fig.skel.get_bone_global_pose(fig._bi["Head"]).basis * _vor).normalized()
		h = clampf(-d.y * 0.45, -0.10, 0.14)
	_auge.set_shader_parameter("blick", v + Vector2(0.0, h))
	_lid = -maxf(0.0, h) * 1.7                                    # schaut es nach oben, geht das Lid mit


func _setzen(form: String, wert: float) -> void:
	for m in netze:
		var i: int = m.find_blend_shape_by_name(form)
		if i >= 0:
			m.set_blend_shape_value(i, wert)


func _reden(dt: float) -> void:
	"""Mund beim Sprechen (anim_mensch.gd sprechen(), z. B. Sätze in der Geschichte), Freude und Schreck im Gesicht"""
	var an = fig.a.get("anim")
	if an == null or _fest.has("mund_auf"):
		return
	var now: float = fig.a.now_s()
	var gf: String = an.gefuehl if now < an._gefuehl_bis else ""
	if gf == "" and now < fig.a.startle_until:
		gf = "schreck"
	var ziel := {"mund_auf": 0.0, "mund_rund": 0.0, "laecheln": RUHE_LAECHELN, "brauen_hoch": 0.0}
	if now < an.sprech_bis:
		_red += dt
		var silbe := 0.5 + 0.5 * sin(_red * 17.0 + 2.6 * sin(_red * 5.3))
		ziel["mund_auf"] = 0.10 + 0.42 * silbe * (0.55 + 0.45 * sin(_red * 2.9 + 1.0))
		ziel["mund_rund"] = 0.45 * clampf(sin(_red * 7.1 + 1.7 * sin(_red * 3.3)), 0.0, 1.0)
		ziel["brauen_hoch"] = 0.35 * clampf(sin(_red * 1.7), 0.0, 1.0)
		ziel["laecheln"] = 0.08
	if gf == "freude":
		ziel["laecheln"] = 0.85
		ziel["brauen_hoch"] = 0.3
	elif gf == "schreck":
		ziel["mund_auf"] = 0.7
		ziel["brauen_hoch"] = 1.0
		ziel["laecheln"] = 0.0
	for f in ziel:
		var v: float = lerpf(float(_mund.get(f, RUHE_LAECHELN if f == "laecheln" else 0.0)), ziel[f], 1.0 - exp(-dt * 22.0))
		if absf(v - float(_mund.get(f, -1.0))) > 0.002 and not _fest.has(f):
			_mund[f] = v
			_setzen(f, v)


func takt(dt: float) -> void:
	"""jedes Bild: blinzeln (alle 2-6 s, manchmal doppelt), der Blick springt ein wenig"""
	if dt > 0.0:
		_reden(dt)
	if dt <= 0.0 or _fest.has("blinzeln_l"):
		return
	_t += dt
	if _t > _zu:
		_bl = 0.24
		_zu = _t + (randf_range(0.3, 0.45) if randf() < 0.15 else randf_range(2.0, 6.0))
	if _bl > 0.0:
		_bl = maxf(0.0, _bl - dt)
		var q := 1.0 - _bl / 0.24
		var z := smoothstep(0.0, 0.35, q) * (1.0 - smoothstep(0.5, 1.0, q))
		_setzen("blinzeln_l", z)
		_setzen("blinzeln_r", z)
	if _t > _naechst:
		_naechst = _t + randf_range(0.7, 3.2)
		_ziel = Vector2(randf_range(-0.16, 0.16), randf_range(-0.06, 0.05)) if randf() < 0.6 else Vector2.ZERO
	_blick = _blick.lerp(_ziel, 1.0 - exp(-dt * 26.0))
	blick(_blick)
	if _bl <= 0.0:
		_setzen("blinzeln_l", _lid)
		_setzen("blinzeln_r", _lid)
