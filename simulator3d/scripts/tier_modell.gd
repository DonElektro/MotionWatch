extends Node
## «Flora und Fauna»: Tiere als echte Modelle mit Skelett und eigenen Bewegungen (Phase 1: der Fuchs; Paket 3 «Tiere echt»:
## Reh, Hund in mehreren Rassen / Farbschlägen, Katze in vier Farbschlägen, Igel; Schritt 2: Wolf, Dachs, Wildschwein, Hase).
## Modelle: Quaternius «Ultimate Animated Animals» (CC0, wie Maggie), mit werkzeuge/tier_modelle.py zu EINEM Netz mit
## Fell-Farben gemacht (Katze und Igel aus dem Fuchs umgeformt); Dateien modelle/<art>_glb.bin, Kennzahlen im GLB
## (scenes[0].extras.moveeye: Rückenhöhe, Augen, Bereiche für das Wärmebild). Fell: shaders/maggie_fell.gdshader
## (Haarstruktur, Randlicht; Farbschlag aus der Helligkeit).
##
## Was gleich bleibt (Wahrheit der Erkennung):
##   - actor.gd bewegt das Tier wie bisher (Weg, Tempo, Flucht, Verhalten aus tiere.gd); das Modell hängt an body_root,
##     Rückenhöhe wie die Grundformen (Hunde: je nach Rasse etwas kleiner / grösser, siehe VARIANTEN).
##   - Das Wärmebild: bis Paket 2 blieben die Zwillinge der Grundformen; jetzt hat das Modell einen eigenen Zwilling
##     (dasselbe Netz, dieselbe Haut, shaders/thermal_tier.gdshader) mit DENSELBEN Temperaturen wie die Grundformen
##     (Rumpf, Kopf, Beine, Augen, kühle Teile - aus ihren Wärme-Materialien gelesen) - die Form passt jetzt zum Bild.
##     WAERME_MODELL = false: wie bisher (Zwillinge der Grundformen).
##   - Der Rahmen der Trainingsbilder (dataset.gd: sichtbare Netze der Ebene 1) kommt aus «pose_aabb», jede 0.2 s aus den
##     Knochen der Pose gerechnet (wie figur.gd).
##   - Die Augen leuchten nachts wie bisher (a.lights, Infrarot-Reflex), jetzt am Kopf-Knochen des Modells.
## Bewegungen: Gehen / Traben (Walk, Tempo nach der Geschwindigkeit), Galopp auf der Flucht, Mäusesprung (Gallop_Jump),
## Schnüffeln (Idle_2_HeadLow), Fressen / Äsen / Graben (Eating), Stehen und Sichern (Idle / Idle_2), weich überblendet;
## Katze: Schleichen tief und langsam; Igel: rollt sich ein (Kopf und Beine verschwinden unter den Stacheln).
## Leistung: die Bewegung wird von Hand weitergerechnet - nah jedes Bild, ab 30 m jedes 3., ab 70 m jedes 6. Bild.
## Nur ab Stufe «normal» (scripts/flora.gd), nicht in Lite und nicht im Prüfstand (--quality): dort die Grundformen wie bisher.
## Schalter für Tests: MW_TIERE=modell | alt (siehe an()).
## haeuser-3, Punkt 5 (02.01.2027): Kuh, Pferd, Schaf, Steinbock, Gämse, Luchs (HOF), dazu die Ziege (stehend auf den Höfen:
## tier_stehend.gd; als Aussehen eines Schafs: als()). Modelle: werkzeuge/tier_hof.py. Anders als bei den zehn Arten davor:
##   - das Wärmebild bleibt bei den Grundformen; im Testlauf, im Prüfstand und mit MW_HOFTIERE=alt auch das Kamerabild
##   - ab GROB_AB m eine grobe Fassung aus denselben Punkten (Kennzahl «grob»), Rahmen aus den äussersten Punkten der Haut («umriss»)
##   - Liegen: eigene Haltung (LIEGEN); Anstrich der Geschichten (bergtal.gd _recolor): faerben()

const WAERME_MODELL := true

# Art -> Rückenhöhe (m, wie die Grundformen von actor.gd: hb × 1.32), Augen-Radius (m), Fellhaare (pro m), Varianten
const ARTEN := {
	"fox": {"ruecken_m": 0.4092, "auge_m": 0.009},
	"deer": {"ruecken_m": 0.726, "auge_m": 0.013},
	"dog": {"ruecken_m": 0.66, "auge_m": 0.01},
	"cat": {"ruecken_m": 0.2904, "auge_m": 0.008},
	"hedgehog": {"ruecken_m": 0.16, "auge_m": 0.004},
	# Paket 3, Schritt 2 (Rückenhöhe wie die Grundformen: Wolf 0.66 + 0.21, Dachs 0.22 + 0.11, Wildschwein 0.58 + 0.26)
	"wolf": {"ruecken_m": 0.87, "auge_m": 0.012},
	"badger": {"ruecken_m": 0.334, "auge_m": 0.006},
	"boar": {"ruecken_m": 0.84, "auge_m": 0.009},
	"hare": {"ruecken_m": 0.37, "auge_m": 0.007},
	# haeuser-3: Rückenhöhe wie die Grundformen (Ziege: wie die stehende Figur von bib_objekte.gd)
	"cow": {"ruecken_m": 1.49, "auge_m": 0.022},
	"horse": {"ruecken_m": 1.65, "auge_m": 0.021},
	"sheep": {"ruecken_m": 0.781, "auge_m": 0.012},
	"goat": {"ruecken_m": 0.82, "auge_m": 0.013},
	"ibex": {"ruecken_m": 1.056, "auge_m": 0.015},
	"chamois": {"ruecken_m": 0.924, "auge_m": 0.013},
	"lynx": {"ruecken_m": 0.726, "auge_m": 0.009},
}
const HOF := ["cow", "horse", "sheep", "goat", "ibex", "chamois", "lynx"]   # Arten aus werkzeuge/tier_hof.py
const GROB_AB := 25.0             # m: ab hier die grobe Fassung (zurück auf fein unter 23 m)
# Liegen: Rumpf tiefer (Anteil der Bauchhöhe «bein_y»), Richtung der Knochen (Modell: +z vorne): Vorderläufe untergeschlagen, Hinterläufe
# unter dem Bauch nach vorne
# gemessen (werkzeuge/tier_ir_bilder.gd): damit ist das Infrarot-Bild je Farbschlag so hell wie die Grundform
const IR_MASS := {"cow": [0.93, 0.89, 0.90], "horse": [0.99, 1.12, 0.84, 0.93], "sheep": [0.6, 0.715], "goat": [0.86], "ibex": [0.92], "chamois": [1.04],
		"lynx": [0.9], "hof_cow": [1.12, 0.95, 0.88, 0.72], "hof_goat": [1.0], "hof_sheep": [0.5]}
const LIEGEN := {"senken": 0.92, "knochen": [
		["FrontUpperLeg", "FrontLowerLeg", Vector3(0.1, -0.55, 0.85)], ["FrontLowerLeg", "FrontFoot", Vector3(0.0, -0.18, -1.0)],
		["FrontFoot", "FrontToe", Vector3(0.0, -0.1, -1.0)],
		["BackLeg", "BackUpperLeg", Vector3(0.25, -0.5, 0.82)], ["BackUpperLeg", "BackLowerLeg", Vector3(0.1, -0.33, -0.95)],
		["BackLowerLeg", "BackFoot", Vector3(0.0, -0.06, 1.0)], ["BackFoot", "BackToe", Vector3(0.0, -0.05, 1.0)]],
		"schwanz": [Vector3(0.0, -0.8, -0.6), Vector3(0.1, -0.55, -0.85), Vector3(0.2, -0.05, -1.0), Vector3(0.3, 0.0, -1.0)]}
		# (Kuh, Pferd: liegt hinten auf; ab dem dritten Schwanzknochen)
const HELL_REF := {"cow": 0.24, "horse": 0.2, "sheep": 0.62, "goat": 0.25, "ibex": 0.3, "chamois": 0.5, "lynx": 0.42}   # faerben()
# Farbschläge: [dunkel, mittel, hell, Helligkeit «hell» im Original] (lineare Farben, maggie_fell.gdshader)
const VARIANTEN := {
	"fox": [{"datei": "fuchs"}],
	"deer": [{"datei": "reh"}],
	# Hund: nach der Farbe der Grundform (actor.gd: braun, schwarz, creme, grau)
	"dog": [{"datei": "hund_shiba", "groesse": 0.8},
			{"datei": "hund_husky", "groesse": 1.0, "farbe": [Color(0.006, 0.006, 0.006), Color(0.014, 0.013, 0.012), Color(0.05, 0.045, 0.04), 0.7]},
			{"datei": "hund_shiba", "groesse": 1.0, "farbe": [Color(0.16, 0.09, 0.03), Color(0.56, 0.38, 0.15), Color(0.84, 0.70, 0.46), 0.7]},
			{"datei": "hund_husky", "groesse": 0.95}],
	# Katze: getigert grau, rot, schwarz, weiss (actor.gd: dieselbe Reihenfolge)
	"cat": [{"datei": "katze"},
			{"datei": "katze", "farbe": [Color(0.30, 0.11, 0.03), Color(0.66, 0.32, 0.10), Color(0.88, 0.68, 0.42), 0.52]},
			{"datei": "katze", "farbe": [Color(0.005, 0.005, 0.005), Color(0.011, 0.010, 0.010), Color(0.03, 0.028, 0.027), 0.52]},
			{"datei": "katze", "farbe": [Color(0.40, 0.38, 0.35), Color(0.66, 0.64, 0.60), Color(0.78, 0.76, 0.72), 0.52]}],
	"hedgehog": [{"datei": "igel"}],
	"wolf": [{"datei": "wolf"}],
	"badger": [{"datei": "dachs"}],
	"boar": [{"datei": "wildschwein"}],
	"hare": [{"datei": "hase"}],
	# haeuser-3: «fell» = Schalter des Fell-Shaders (kante: Flecken als Maske, weiss = Grundfarbe)
	# Kuh: schwarz-weiss, rotbraun-weiss, Braunvieh (actor.gd: dieselbe Reihenfolge), Eringer (nur stehend)
	"cow": [{"datei": "kuh", "fell": {"rand": 0.3, "kante": 1.0, "weiss": Vector3(0.72, 0.70, 0.66), "umfaerben": 1.0, "hell_ref": 0.36,
				"f_dunkel": Vector3(0.010, 0.009, 0.009), "f_mittel": Vector3(0.020, 0.018, 0.018), "f_hell": Vector3(0.40, 0.35, 0.31)}},
			{"datei": "kuh", "fell": {"rand": 0.3, "kante": 1.0, "weiss": Vector3(0.72, 0.69, 0.62)}},
			{"datei": "kuh", "fell": {"rand": 0.3, "kante": 1.0, "weiss": Vector3(0.21, 0.145, 0.095), "umfaerben": 1.0, "hell_ref": 0.24,
				"f_dunkel": Vector3(0.05, 0.035, 0.025), "f_mittel": Vector3(0.20, 0.137, 0.09), "f_hell": Vector3(0.28, 0.22, 0.17)}},
			{"datei": "kuh", "fell": {"rand": 0.3, "kante": 1.0, "weiss": Vector3(0.030, 0.019, 0.014), "umfaerben": 1.0, "hell_ref": 0.36,
				"f_dunkel": Vector3(0.012, 0.009, 0.008), "f_mittel": Vector3(0.026, 0.016, 0.012), "f_hell": Vector3(0.16, 0.12, 0.10)}}],
	# Pferd: Brauner, Rappe, Schimmel, Fuchs
	"horse": [{"datei": "pferd", "fell": {"rand": 0.3}},
			{"datei": "pferd", "fell": {"rand": 0.3, "umfaerben": 1.0, "hell_ref": 0.2, "f_dunkel": Vector3(0.008, 0.007, 0.007),
				"f_mittel": Vector3(0.022, 0.017, 0.014), "f_hell": Vector3(0.04, 0.03, 0.025)}},
			{"datei": "pferd", "fell": {"rand": 0.3, "umfaerben": 1.0, "hell_ref": 0.2, "f_dunkel": Vector3(0.30, 0.29, 0.28),
				"f_mittel": Vector3(0.55, 0.54, 0.52), "f_hell": Vector3(0.68, 0.67, 0.64)}},
			{"datei": "pferd", "fell": {"rand": 0.3, "umfaerben": 1.0, "hell_ref": 0.2, "f_dunkel": Vector3(0.20, 0.09, 0.03),
				"f_mittel": Vector3(0.34, 0.14, 0.045), "f_hell": Vector3(0.42, 0.2, 0.075)}}],
	# Schaf: weisses Alpenschaf, schwarzbraunes Bergschaf (etwa jedes siebte, siehe _variante)
	"sheep": [{"datei": "schaf", "fell": {"rand": 0.3, "wolle": 1.0}},
			{"datei": "schaf", "fell": {"rand": 0.3, "wolle": 1.0, "umfaerben": 1.0, "hell_ref": 0.62, "f_dunkel": Vector3(0.018, 0.013, 0.011),
				"f_mittel": Vector3(0.05, 0.034, 0.025), "f_hell": Vector3(0.10, 0.068, 0.048)}}],
	"goat": [{"datei": "ziege", "fell": {"rand": 0.3}}],
	"ibex": [{"datei": "steinbock", "fell": {"rand": 0.3}}],
	"chamois": [{"datei": "gaemse", "fell": {"rand": 0.3}}],
	"lynx": [{"datei": "luchs", "fell": {"rand": 0.3, "flecken": 6.5}}],
}
const GAEMSE_WINTER := {"umfaerben": 1.0, "hell_ref": 0.5, "f_dunkel": Vector3(0.016, 0.012, 0.010), "f_mittel": Vector3(0.050, 0.034, 0.024),
		"f_hell": Vector3(0.58, 0.50, 0.38)}
const FARBE_ALT := {   # actor.gd _build_animal: die Grundfarben vor dem Aufhellen (Index = Variante)
	"dog": [Color(0.45, 0.35, 0.22), Color(0.1, 0.1, 0.1), Color(0.85, 0.75, 0.55), Color(0.6, 0.55, 0.5)],
	"cat": [Color(0.35, 0.33, 0.3), Color(0.85, 0.5, 0.2), Color(0.1, 0.1, 0.1), Color(0.9, 0.88, 0.85)],
	"cow": [Color(0.95, 0.93, 0.9), Color(0.55, 0.36, 0.2), Color(0.7, 0.55, 0.4)],
	"horse": [Color(0.45, 0.28, 0.15), Color(0.2, 0.14, 0.1), Color(0.75, 0.72, 0.68), Color(0.6, 0.42, 0.25)],
}
const REH_WINTER := [Color(0.025, 0.02, 0.016), Color(0.24, 0.19, 0.14), Color(0.62, 0.59, 0.54), 0.36]   # Okt. - April
const SCHRITT := [0.75, 3.2]      # m/s beim Fuchs (Rücken 0.41 m), bei denen Walk / Gallop mit Tempo 1 ohne Rutschen laufen
# (die alte Liste DATEI bleibt der Schalter für actor.gd: welche Arten ein Modell bekommen)
const DATEI := {"fox": "fuchs", "deer": "reh", "dog": "hund", "cat": "katze", "hedgehog": "igel", "wolf": "wolf",
		"badger": "dachs", "boar": "wildschwein", "hare": "hase",
		"cow": "kuh", "horse": "pferd", "sheep": "schaf", "ibex": "steinbock", "chamois": "gaemse", "lynx": "luchs"}
# Schwanz-Haltung (Grad um die Querachse des Knochens, nach der Bewegung dazu): die Katze trägt ihn hoch, beim Schleichen tief
const SCHWANZ_HOCH := {"cat": [["Tail1", -55.0], ["Tail2", -25.0], ["Tail3", 15.0], ["Tail5", 20.0]]}
const BEINE := ["FrontUpperLeg", "FrontLowerLeg", "BackUpperLeg", "BackLowerLeg"]
# Hase in Ruhe: «gedrückt» sitzen - Keule nach vorne, Unterschenkel nach hinten, Hinterpfote flach (Grad um die Querachse
# der Knochen); der Körper sinkt um SENKEN Modell-Einheiten (werkzeuge: Pfoten dann am Boden)
const HOCKE := {"hare": {"bones": [["BackLeg", -45.0], ["BackUpperLeg", 90.0], ["BackLowerLeg", 45.0]], "senken": 0.9}}

static var _cache := {}           # datei -> {"bytes", "meta"}
static var fehler := ""

var a
var kind := ""
var meta := {}
var sk: Skeleton3D
var mi: MeshInstance3D
var th: MeshInstance3D
var ap: AnimationPlayer
var holder: Node3D
var einheit := 0.17               # m pro Modell-Einheit
var _cur := ""
var _box_t := 0.0
var _lod_t := 0.0
var _lod_n := 1
var _frame := 0
var _acc := 0.0
var _stp := [0.75, 3.2]
var _igel_bones: Array = []
var _schwanz: Array = []          # [bone, Grad]
var _beine: Array = []            # [bone, Faktor] fürs Liegen
var _tief := 1.0
var _schwanz_k := 1.0
var _hocke: Array = []            # [bone, Grad]
var _hocke_k := 0.0
var _hof := false
var _alt := false                 # haeuser-3: gerade die Grundformen zeigen (Testlauf, Prüfstand, Schalter)
var _alt_t := 0.0
var _ir := false
var _ir_k := 1.0                  # faerben(): sehr helles Fell (gemessen)
var _schlag := 0                  # Nummer des Farbschlags
var _formen: Array = []           # [Grundformen der Ebene 1]
var _eigene: Array = []           # Netze des Modells (Körper, Augen)
var _fein: Mesh = null
var _schatten: MeshInstance3D = null
var _grob: Mesh = null
var _umriss: Array = []           # [Knochen, PackedVector3Array]
var _liegen: Array = []           # [Knochen, Kind, Richtung]
var _schwanz_b := -1


static func an(stufe: String) -> bool:
	"""Modelle ab Stufe normal / hoch (flora.gd). Für Tests: Umgebung MW_TIERE=modell (immer, auch im Prüfstand mit
	--quality, z. B. Erkennungstest mit den neuen Tieren, ohne die Pflanzen zu ändern) bzw. MW_TIERE=alt (nie)"""
	var e := OS.get_environment("MW_TIERE")
	if e == "modell":
		return true
	if e == "alt":
		return false
	return stufe in ["normal", "hoch"]


static func _datei_laden(datei: String) -> Dictionary:
	if _cache.has(datei):
		return _cache[datei]
	var p := "res://modelle/%s_glb.bin" % datei
	var b := FileAccess.get_file_as_bytes(p) if FileAccess.file_exists(p) else PackedByteArray()
	if b.size() > 2 and b[0] == 0x1f and b[1] == 0x8b:       # gepackt (gzip), werkzeuge/tier_modelle.py / tier_hof.py
		b = b.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP)
	var e := {"bytes": b, "meta": {}}
	if b.is_empty():
		fehler = "Modell fehlt: " + p
	_cache[datei] = e
	return e


static func verfuegbar(k: String) -> bool:
	if not VARIANTEN.has(k):
		return false
	return not (_datei_laden(str(VARIANTEN[k][0]["datei"]))["bytes"] as PackedByteArray).is_empty()


static func soll_alt(m) -> bool:
	"""haeuser-3: im Testlauf, im Prüfstand und mit MW_HOFTIERE=alt zeigen die Tiere aus HOF ihre Grundformen"""
	if OS.get_environment("MW_HOFTIERE") == "alt":
		return true
	if m == null:
		return false
	if m.get("testrun") != null and m.testrun.running:
		return true
	return m.get("pruef") != null and m.pruef.running


static func infrarot(m) -> bool:
	"""haeuser-3: Nacht, und die Kopf-Kamera sieht nur mit Infrarot-Licht (wie main.gd _auto_exposure)"""
	return m != null and m.has_method("ir_on") and m.is_dark() and m.ir_on() and not (m.white_light != null and m.white_light.light_energy > 0.0)


static func ir_ziel(formen: Array, k: String, farbschlag := 0) -> float:
	"""mittlere Helligkeit (linear) der Grundform, nach Fläche gewichtet: so hell ist das Fell im Infrarot-Bild"""
	var s := 0.0
	var w := 0.0
	for n in formen:
		if not is_instance_valid(n) or (n as MeshInstance3D).mesh == null:
			continue
		var g := n as MeshInstance3D
		var c := Color.BLACK
		if g.material_override is StandardMaterial3D and not (g.material_override as StandardMaterial3D).vertex_color_use_as_albedo:
			c = (g.material_override as StandardMaterial3D).albedo_color
		else:                                                # Kisten der Höfe: Farbe in den Ecken
			var cols = g.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
			if cols == null or (cols as PackedColorArray).is_empty():
				continue
			c = cols[0]
		var q: Vector3 = g.mesh.get_aabb().size * g.scale.abs()
		var f: float = q.x * q.y + q.y * q.z + q.x * q.z
		s += f * c.srgb_to_linear().get_luminance()
		w += f
	return clampf((s / w if w > 0.0 else 0.3) * float(IR_MASS[k][farbschlag]), 0.01, 0.95)


static func szene(e: Dictionary) -> Node3D:
	"""das Modell aus der geladenen Datei (_datei_laden) bauen; die Kennzahlen stehen danach in e["meta"]"""
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if (e["bytes"] as PackedByteArray).is_empty():
		return null
	if doc.append_from_buffer(e["bytes"], "", st) != OK:
		fehler = "Modell nicht lesbar"
		return null
	if (e["meta"] as Dictionary).is_empty():
		var js = st.json
		if typeof(js) == TYPE_DICTIONARY and js.has("scenes"):
			var sc0 = js["scenes"][0]
			if typeof(sc0) == TYPE_DICTIONARY and sc0.has("extras"):
				e["meta"] = sc0["extras"].get("moveeye", {})
	return doc.generate_scene(st) as Node3D


static func netze(e: Dictionary, mi_: MeshInstance3D) -> Array:
	"""haeuser-3: [feines Netz, grobes Netz] einer Datei, für alle Tiere dieselben zwei (das grobe nutzt Punkte des feinen)"""
	if not e.has("fein"):
		e["fein"] = mi_.mesh
		var g: Array = (e["meta"] as Dictionary).get("grob", [])
		if g.is_empty():
			e["grob"] = mi_.mesh
			return [e["fein"], e["grob"]]
		var alt_: Array = mi_.mesh.surface_get_arrays(0)
		var nr := {}
		var idx := PackedInt32Array()
		var punkte := PackedInt32Array()
		for v in g:
			var i := int(v)
			if not nr.has(i):
				nr[i] = punkte.size()
				punkte.append(i)
			idx.append(nr[i])
		# (die Reihenfolge der Ecken hat Godot beim Lesen umgedreht)
		for i in range(0, idx.size(), 3):
			var t := idx[i + 1]
			idx[i + 1] = idx[i + 2]
			idx[i + 2] = t
		var neu_ := []
		neu_.resize(Mesh.ARRAY_MAX)
		var n_alt: int = (alt_[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
		for k in range(Mesh.ARRAY_MAX):
			if alt_[k] == null or k == Mesh.ARRAY_INDEX:
				continue
			var je: int = alt_[k].size() / n_alt
			var ziel = alt_[k].duplicate()
			ziel.resize(punkte.size() * je)
			for j in range(punkte.size()):
				for q in range(je):
					ziel[j * je + q] = alt_[k][punkte[j] * je + q]
			neu_[k] = ziel
		neu_[Mesh.ARRAY_INDEX] = idx
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, neu_)
		e["grob"] = am
	return [e["fein"], e["grob"]]


static func schatten(mi_: MeshInstance3D, grob_: Mesh) -> MeshInstance3D:
	"""haeuser-3: den Schatten wirft immer die grobe Fassung (spart die meisten Dreiecke), das Modell selbst keinen"""
	var s := MeshInstance3D.new()
	s.name = "schatten"
	s.mesh = grob_
	s.skin = mi_.skin
	s.material_override = StandardMaterial3D.new()
	s.layers = mi_.layers
	s.extra_cull_margin = 1.0
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	mi_.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi_.get_parent().add_child(s)
	s.transform = mi_.transform
	s.skeleton = mi_.skeleton
	return s


static func fell_hof(k: String, v: Dictionary, meta_: Dictionary, einheit_: float, winter: bool) -> ShaderMaterial:
	"""haeuser-3: Fell der Arten aus HOF (tier_fell.gdshader)"""
	var fm := ShaderMaterial.new()
	fm.shader = load("res://shaders/tier_fell.gdshader")
	fm.set_shader_parameter("haar", 370.0 * einheit_)
	fm.set_shader_parameter("bein_y", float(meta_.get("bein_y", 1.35)))
	for p: String in v.get("fell", {}):
		fm.set_shader_parameter(p, v["fell"][p])
	if k == "chamois" and winter:
		for p: String in GAEMSE_WINTER:
			fm.set_shader_parameter(p, GAEMSE_WINTER[p])
	return fm


static func _variante(act, k: String) -> int:
	"""Farbschlag / Rasse aus der Farbe der Grundform (actor.gd würfelt sie schon - kein neuer Zufall)"""
	var vs: Array = VARIANTEN[k]
	if vs.size() < 2:
		return 0
	if k == "sheep":
		return 1 if hash(act.get_instance_id()) % 7 == 0 else 0
	var c := Color(-1, -1, -1)
	for n in act.body_root.get_children():
		if n is MeshInstance3D and (n as MeshInstance3D).layers == 1 and (n as MeshInstance3D).material_override is StandardMaterial3D:
			c = ((n as MeshInstance3D).material_override as StandardMaterial3D).albedo_color
			break
	if c.r < 0.0 or not FARBE_ALT.has(k):
		return act.get_instance_id() % vs.size()
	var best := 0
	var bd := INF
	var pal: Array = FARBE_ALT[k]
	for i in range(pal.size()):
		var p: Color = pal[i]
		# die Grundfarbe ist bis zu 15 % aufgehellt (col.lerp(col.lightened(0.15), randf())): mit beiden Enden vergleichen
		var dd: float = minf(Vector3(c.r - p.r, c.g - p.g, c.b - p.b).length(),
				Vector3(c.r - p.lightened(0.15).r, c.g - p.lightened(0.15).g, c.b - p.lightened(0.15).b).length())
		if dd < bd:
			bd = dd
			best = i
	return best


static func als(act, art: String) -> Node:
	"""haeuser-3: ein Tier sieht aus wie eine andere Art (die Ziege der Aufgabe ist in actor.gd ein Schaf); Art, Grösse, Verhalten
	und Wärmebild bleiben"""
	var tm = act.get_node_or_null("tier_modell")
	if tm == null or not verfuegbar(art):
		return tm
	act.remove_child(tm)
	tm.holder.free()
	tm.free()
	return bauen(act, art)


static func bauen(act, art := "") -> Node:
	"""das Modell an actor.gd (Tier) hängen; null = nicht möglich (dann bleiben die Grundformen)"""
	var k: String = act.kind if art == "" else art
	if not verfuegbar(k):
		return null
	var vi := _variante(act, k)
	var v: Dictionary = VARIANTEN[k][vi]
	var e := _datei_laden(str(v["datei"]))
	if (e["bytes"] as PackedByteArray).is_empty():
		return null
	var sc := szene(e)
	if sc == null:
		return null
	var r = load("res://scripts/tier_modell.gd").new()
	r.name = "tier_modell"
	if not r._aufbauen(act, k, sc, v, e["meta"]):
		r.free()
		sc.free()
		return null
	return r


func _twin_temps() -> Dictionary:
	"""die Temperaturen der Grundformen (ihre Wärme-Zwillinge, Ebene 2): Rumpf, Kopf, Beine, Augen, kühlste Teile"""
	var all: Array = []
	var body := NAN
	for n in a.body_root.find_children("*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		if m.layers != 2 or not (m.material_override is ShaderMaterial):
			continue
		var t = (m.material_override as ShaderMaterial).get_shader_parameter("temp")
		if t == null:
			continue
		all.append(float(t))
		if is_nan(body) and m.get_parent() == a.body_root:
			body = float(t)
	if all.is_empty():
		return {}
	var head_t: Array = []
	if a.head != null:
		for n in a.head.get_children():
			if n is MeshInstance3D and (n as MeshInstance3D).layers == 2 and (n as MeshInstance3D).material_override is ShaderMaterial:
				var t2 = ((n as MeshInstance3D).material_override as ShaderMaterial).get_shader_parameter("temp")
				if t2 != null:
					head_t.append(float(t2))
	var leg_t: Array = []
	if not a.legs.is_empty() and is_instance_valid(a.legs[0][0]):
		for n in (a.legs[0][0] as Node).find_children("*", "MeshInstance3D", true, false):
			if (n as MeshInstance3D).layers == 2 and (n as MeshInstance3D).material_override is ShaderMaterial:
				var t3 = ((n as MeshInstance3D).material_override as ShaderMaterial).get_shader_parameter("temp")
				if t3 != null:
					leg_t.append(float(t3))
	all.sort()
	var eye: float = all[all.size() - 1]
	var hd := body
	var hs: Array = head_t.filter(func(x): return x < eye - 0.01)
	if not hs.is_empty():
		hs.sort()
		hd = hs[hs.size() - 1]
	var lg := body
	if not leg_t.is_empty():
		leg_t.sort()
		lg = leg_t[leg_t.size() / 2]
	return {"rumpf": body, "kopf": hd, "beine": lg, "auge": eye, "kuehl": all[0]}


func _aufbauen(act, k: String, sc: Node3D, v: Dictionary, m: Dictionary) -> bool:
	a = act
	kind = k
	meta = m
	var sks := sc.find_children("*", "Skeleton3D", true, false)
	var mis := sc.find_children("*", "MeshInstance3D", true, false)
	var aps := sc.find_children("*", "AnimationPlayer", true, false)
	if sks.is_empty() or mis.is_empty() or aps.is_empty() or meta.is_empty():
		fehler = "Modell ohne Skelett / Bewegungen / Kennzahlen"
		return false
	sk = sks[0]
	mi = mis[0]
	ap = aps[0]
	var art: Dictionary = ARTEN[k]
	var groesse: float = float(v.get("groesse", 1.0))
	_hof = k in HOF
	_schlag = maxi(0, (VARIANTEN[k] as Array).find(v))
	if _hof and ARTEN.has(act.kind):
		art = ARTEN[act.kind]                                # als(): so gross wie die Art, die das Tier bleibt
	einheit = float(art["ruecken_m"]) * groesse / float(meta["ruecken"])
	var temps := _twin_temps() if WAERME_MODELL and not _hof else {}
	# the visible basic shapes go (layer 1); their thermal twins (layer 2) too when the model has its own twin
	for n in a.body_root.find_children("*", "MeshInstance3D", true, false):
		var bm := n as MeshInstance3D
		if _hof and bm.layers == 1 and (bm.visible or act.has_meta("hof_formen")):
			_formen.append(bm)
		if bm.layers == 1 or (bm.layers == 2 and not temps.is_empty()):
			bm.visible = false
	if _hof:
		act.set_meta("hof_formen", true)
	holder = Node3D.new()
	holder.name = "modell"
	holder.basis = Basis(Vector3.UP, PI).scaled(Vector3.ONE * einheit)   # the model looks to +z
	a.body_root.add_child(holder)
	holder.add_child(sc)
	var lite := Engine.has_meta("lite") and bool(Engine.get_meta("lite"))
	var fm := ShaderMaterial.new()
	fm.shader = load("res://shaders/maggie_fell.gdshader")
	fm.set_shader_parameter("fein", 0.0 if lite else 1.0)
	fm.set_shader_parameter("haar", 370.0 * einheit)          # gleich dicht wie beim Fuchs (63 pro Einheit)
	fm.set_shader_parameter("rand", 0.45)
	fm.set_shader_parameter("bein_y", float(meta.get("bein_y", 1.35)))
	var farbe = v.get("farbe", null)
	if k == "deer" and _winterfell():
		farbe = REH_WINTER
	if farbe != null:
		var f: Array = farbe
		fm.set_shader_parameter("umfaerben", 1.0)
		fm.set_shader_parameter("f_dunkel", Vector3(f[0].r, f[0].g, f[0].b))
		fm.set_shader_parameter("f_mittel", Vector3(f[1].r, f[1].g, f[1].b))
		fm.set_shader_parameter("f_hell", Vector3(f[2].r, f[2].g, f[2].b))
		fm.set_shader_parameter("hell_ref", float(f[3]))
	if _hof:
		fm = fell_hof(k, v, meta, einheit, _winterfell())
		if lite:
			fm.set_shader_parameter("fein", 0.0)
		var nz := netze(_datei_laden(str(v["datei"])), mi)
		_fein = nz[0]
		_grob = nz[1]
		mi.mesh = _fein
	mi.set_surface_override_material(0, fm)
	mi.layers = 1
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if lite else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	mi.extra_cull_margin = 1.0
	if not temps.is_empty():
		_waerme_zwilling(temps)
	_augen()
	if _hof:
		if not lite:
			_schatten = schatten(mi, _grob)
		_hof_vorbereiten()
	if k == "deer" and _bock():
		_geweih(temps)
	if k == "boar":
		_hauer(temps)
	if k == "hedgehog":
		for bn in ["Head", "Neck3", "FrontUpperLeg.L", "FrontUpperLeg.R", "BackUpperLeg.L", "BackUpperLeg.R", "Tail1"]:
			var bi := sk.find_bone(bn)
			if bi >= 0:
				_igel_bones.append(bi)
	if HOCKE.has(k):
		for e in HOCKE[k]["bones"]:
			for side in [".L", ".R"]:
				var hb := sk.find_bone(str(e[0]) + side)
				if hb >= 0:
					_hocke.append([hb, deg_to_rad(float(e[1]))])
		_hocke_k = 1.0
	for e in SCHWANZ_HOCH.get(k, []):
		var ti := sk.find_bone(str(e[0]))
		if ti >= 0:
			_schwanz.append([ti, deg_to_rad(float(e[1]))])
	for side in [".L", ".R"]:
		for bn in BEINE:
			var li := sk.find_bone(bn + side)
			if li >= 0:
				# zum Liegen: Oberschenkel / Oberarm nach hinten / vorne, der Unterlauf gefaltet
				_beine.append([li, (1.0 if bn.begins_with("Front") else -1.0) * (1.0 if bn.ends_with("UpperLeg") else -2.0)])
	for an in ap.get_animation_list():
		var anim := ap.get_animation(an)
		if anim != null:
			anim.loop_mode = Animation.LOOP_NONE if an == "Gallop_Jump" else Animation.LOOP_LINEAR
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var gr: float = float(art["ruecken_m"]) * groesse / 0.4092
	_stp = [SCHRITT[0] * gr, SCHRITT[1] * gr]
	if meta.has("walk_v"):                                   # gemessen: bei diesem Tempo rutschen die Hufe nicht
		_stp = [float(meta["walk_v"]) * einheit, float(meta["gallop_v"]) * einheit]
	_play("Idle_2", 0.0)
	ap.seek(float(a.get_instance_id() % 997) / 997.0 * 2.0, true)   # (no randf(): the global random numbers stay the same)
	process_priority = 120                                   # after actor.gd and tiere.gd
	a.add_child(self)
	_update_box()
	return true


func _hof_vorbereiten() -> void:
	"""haeuser-3: eigene Netze, Kästen der Haut, Knochen zum Liegen"""
	for n in holder.find_children("*", "MeshInstance3D", true, false):
		_eigene.append(n)
	for e: Array in meta.get("umriss", []):
		var bi := sk.find_bone(str(e[0]))
		if bi >= 0:
			var p := PackedVector3Array()
			for i in range(1, e.size(), 3):
				p.append(Vector3(e[i], e[i + 1], e[i + 2]))
			_umriss.append([bi, p])
	_liegen = liege_knochen(sk, meta)
	if kind == "cow":
		_schwanz_b = sk.find_bone("Tail2")


func _alt_stellen(alt: bool) -> void:
	_alt = alt
	holder.visible = not alt
	for n: MeshInstance3D in _eigene:                        # (auch einzeln: dataset.gd schaut auf «visible» des Netzes)
		if is_instance_valid(n):
			n.visible = not alt
	for n in _formen:
		if is_instance_valid(n):
			(n as MeshInstance3D).visible = alt


func _ir_stellen() -> void:
	var fm := mi.get_surface_override_material(0) as ShaderMaterial
	if _ir:
		fm.set_shader_parameter("ir_ziel", ir_ziel(_formen, kind, _schlag) * _ir_k)   # (jetzt erst: _recolor kann dazwischen gewesen sein)
	fm.set_shader_parameter("infrarot", 1.0 if _ir else 0.0)


func gehoert(n: Node) -> bool:
	"""ist das ein Netz des Modells (nicht der Grundform)?"""
	return n in _eigene


func faerben(col: Color) -> bool:
	"""Anstrich (bergtal.gd _recolor): das Fell bekommt die Farbe, Augen, Nase, Hufe, Hörner und die weissen Stellen der Kuh bleiben.
	false: nicht zuständig (die zehn Arten davor werden angestrichen wie bisher)"""
	if not _hof:
		return false
	var fm := mi.get_surface_override_material(0) as ShaderMaterial
	var c := col.srgb_to_linear()
	var v := Vector3(c.r, c.g, c.b)
	_ir_k = 0.88 if c.get_luminance() > 0.5 else 1.0
	fm.set_shader_parameter("umfaerben", 1.0)
	fm.set_shader_parameter("f_dunkel", v * 0.42)
	fm.set_shader_parameter("f_mittel", v * 0.85)
	fm.set_shader_parameter("f_hell", v.lerp(Vector3.ONE, 0.08))
	fm.set_shader_parameter("hell_ref", float(HELL_REF[kind]))
	return true


func _winterfell() -> bool:
	var d := 196
	if a.main != null and a.main.has_method("day_of_year"):
		d = int(a.main.day_of_year())
	return d >= 285 or d < 115                               # Reh: graues Winterhaar etwa Mitte Oktober bis April


func _bock() -> bool:
	"""actor.gd hat dem Reh (zu 40 %) ein Geweih gegeben: zwei schmale Zylinder am Kopf - dann ist es ein Bock"""
	if a.head == null:
		return false
	for n in a.head.get_children():
		if n is MeshInstance3D and (n as MeshInstance3D).mesh is CylinderMesh:
			return true
	return false


func _waerme_zwilling(t: Dictionary) -> void:
	var tm := ShaderMaterial.new()
	tm.shader = load("res://shaders/thermal_tier.gdshader")
	tm.set_shader_parameter("spread", 0.6)
	tm.set_shader_parameter("t_rumpf", float(t["rumpf"]))
	tm.set_shader_parameter("t_kopf", float(t["kopf"]))
	tm.set_shader_parameter("t_beine", float(t["beine"]))
	tm.set_shader_parameter("t_auge", float(t["auge"]))
	tm.set_shader_parameter("t_kuehl", float(t["kuehl"]))
	for key in ["kopf_z", "kopf_y", "bein_y", "schwanz_z"]:
		tm.set_shader_parameter(key, float(meta.get(key, 0.0)))
	tm.set_shader_parameter("einheit", einheit)
	if a.main != null and a.main.has_method("th_reg"):
		a.main.th_reg(tm)
	th = MeshInstance3D.new()
	th.name = "waerme"
	th.mesh = mi.mesh
	th.skin = mi.skin
	th.material_override = tm
	th.layers = 2
	th.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	th.extra_cull_margin = 1.0
	mi.get_parent().add_child(th)
	th.transform = mi.transform
	th.skeleton = mi.skeleton


func _augen() -> void:
	"""eyes: they shine in the light at night (like _eyes in actor.gd) - on the head bone of the model"""
	var hi := sk.find_bone("Head")
	if hi < 0:
		return
	var ba := BoneAttachment3D.new()
	ba.bone_name = "Head"
	sk.add_child(ba)
	var inv := sk.get_bone_global_rest(hi).affine_inverse()
	var em := StandardMaterial3D.new()
	em.albedo_color = Color(0.03, 0.025, 0.02)
	em.roughness = 0.1
	em.emission_enabled = true
	em.emission = Color(0.9, 0.95, 0.8)
	em.emission_energy_multiplier = 0.0
	a.lights.append(em)
	var r: float = float(ARTEN[kind]["auge_m"]) / einheit
	var eye := SphereMesh.new()
	eye.radius = r
	eye.height = r * 1.5
	eye.radial_segments = 8
	eye.rings = 4
	var p0: Array = meta.get("augen", [0.2, 2.0, 2.0])
	for s in [-1.0, 1.0]:
		var e := MeshInstance3D.new()
		e.mesh = eye
		e.material_override = em
		e.layers = 1
		e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		e.position = inv * Vector3(float(p0[0]) * s, float(p0[1]), float(p0[2]) + r * 0.4)
		ba.add_child(e)


static var _geweih_mesh: ArrayMesh = null


func _geweih(t: Dictionary) -> void:
	"""Rehbock: kurzes Gehörn (Sechser, ~20 cm) mit Rosen, rau und dunkel, Enden hell - am Kopf-Knochen"""
	var hi := sk.find_bone("Head")
	if hi < 0:
		return
	if _geweih_mesh == null:
		var stt := SurfaceTool.new()
		stt.begin(Mesh.PRIMITIVE_TRIANGLES)
		var parts: Array = []
		for s in [-1.0, 1.0]:
			# [Start (m, vom Scheitel), Richtung, Länge, Radius unten, oben, Farbe]
			var base := Vector3(0.035 * s, 0.0, 0.0)
			var up := Vector3(0.18 * s, 1.0, 0.12).normalized()
			parts.append([base, up, 0.025, 0.017, 0.016, Color(0.30, 0.25, 0.20)])                  # Rose
			parts.append([base + up * 0.02, up, 0.2, 0.011, 0.005, Color(0.22, 0.17, 0.12)])        # Stange
			parts.append([base + up * 0.09, Vector3(0.1 * s, 0.6, 1.0).normalized(), 0.055, 0.006, 0.0025, Color(0.30, 0.24, 0.17)])   # Vordersprosse
			parts.append([base + up * 0.15, Vector3(0.05 * s, 0.4, -1.0).normalized(), 0.045, 0.005, 0.002, Color(0.30, 0.24, 0.17)])  # Hintersprosse
		for p in parts:
			var cm := CylinderMesh.new()
			cm.top_radius = p[4]
			cm.bottom_radius = p[3]
			cm.height = p[2]
			cm.radial_segments = 6
			cm.rings = 1
			var dirv: Vector3 = p[1]
			var b := Basis()
			var ax := Vector3.UP.cross(dirv)
			if ax.length() > 1e-4:
				b = Basis(ax.normalized(), Vector3.UP.angle_to(dirv))
			var tf := Transform3D(b, (p[0] as Vector3) + dirv * float(p[2]) * 0.5)
			var mt := StandardMaterial3D.new()
			mt.albedo_color = p[5]
			stt.set_color(p[5])
			var arr := cm.get_mesh_arrays()
			var cols := PackedColorArray()
			cols.resize((arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).size())
			cols.fill(p[5])
			arr[Mesh.ARRAY_COLOR] = cols
			var tmp := ArrayMesh.new()
			tmp.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			stt.append_from(tmp, 0, tf)
		_geweih_mesh = stt.commit()
	var ba := BoneAttachment3D.new()
	ba.bone_name = "Head"
	sk.add_child(ba)
	var inv := sk.get_bone_global_rest(hi).affine_inverse()
	var top: Array = meta.get("kopf_oben", [0.0, 4.0, 2.0])
	var g := MeshInstance3D.new()
	g.mesh = _geweih_mesh
	var gm := StandardMaterial3D.new()
	gm.vertex_color_use_as_albedo = true
	gm.roughness = 0.9
	g.material_override = gm
	g.layers = 1
	# in model units: the mesh is in metres
	g.transform = inv * Transform3D(Basis().scaled(Vector3.ONE / einheit), Vector3(float(top[0]), float(top[1]) - 0.01 / einheit, float(top[2])))
	ba.add_child(g)
	if not t.is_empty() and a.main != null:
		var gt := MeshInstance3D.new()
		gt.mesh = _geweih_mesh
		gt.material_override = a.main.tmat_fixed(float(t["kuehl"]))
		gt.layers = 2
		gt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		gt.transform = g.transform
		ba.add_child(gt)


func _hauer(t: Dictionary) -> void:
	"""Wildschwein: kurze, nach oben gebogene Hauer (Eckzähne) seitlich hinter der Rüsselscheibe - am Kopf-Knochen"""
	var hi := sk.find_bone("Head")
	if hi < 0:
		return
	var ba := BoneAttachment3D.new()
	ba.bone_name = "Head"
	sk.add_child(ba)
	var inv := sk.get_bone_global_rest(hi).affine_inverse()
	var nase: Array = meta.get("nase", [0.0, 1.6, 2.3])
	var cm := CylinderMesh.new()
	cm.top_radius = 0.0
	cm.bottom_radius = 0.009 / einheit
	cm.height = 0.065 / einheit
	cm.radial_segments = 5
	cm.rings = 1
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color(0.86, 0.83, 0.74)
	mt.roughness = 0.4
	for s in [-1.0, 1.0]:
		var base := Vector3(s * 0.052 / einheit, float(nase[1]) - 0.045 / einheit, float(nase[2]) - 0.06 / einheit)
		var b := Basis(Vector3.FORWARD, -s * 0.5) * Basis(Vector3.RIGHT, -0.35)    # nach oben, aussen, leicht nach hinten
		for layer in [1, 2]:
			if layer == 2 and t.is_empty():
				continue
			var m := MeshInstance3D.new()
			m.mesh = cm
			m.material_override = mt if layer == 1 else a.main.tmat_fixed(float(t["kuehl"]))
			m.layers = layer
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.transform = inv * Transform3D(b, base + b.y * cm.height * 0.5)
			ba.add_child(m)


func _play(n: String, blend := 0.3, spd := 1.0) -> void:
	if not ap.has_animation(n):
		return
	if n != _cur:
		ap.play(n, blend)
		_cur = n
	ap.speed_scale = spd


func _process(dt: float) -> void:
	if a == null or not is_instance_valid(a):
		return
	if _hof:
		_alt_t -= dt
		if _alt_t <= 0.0:
			_alt_t = 0.1
			if soll_alt(a.main) != _alt:
				_alt_stellen(not _alt)
			if infrarot(a.main) != _ir:
				_ir = not _ir
				_ir_stellen()
		if _alt:
			return
	var spd: float = float(a.cur_speed)
	var st := ""
	var curl := 0.0
	if a.main != null and a.main.get("tiere") != null:
		var s = a.main.tiere._st.get(a.get_instance_id(), null)
		if typeof(s) == TYPE_DICTIONARY:
			st = str(s.get("st", ""))
			curl = float(s.get("k", 0.0)) if kind == "hedgehog" else 0.0
	var leap: bool = kind == "deer" and bool(a.fled) and spd > 2.0
	var lie: float = float(a.get("_lie_k")) if a.get("_lie_k") != null else 0.0
	if st == "pounce":
		_play("Gallop_Jump", 0.15)
	elif curl > 0.5 or st == "press":
		_play("Idle_2_HeadLow", 0.3, 0.3)                     # Igel eingerollt / Hase drückt sich ins Gras
	elif spd <= 0.04 and st in ["alert", "lookback", "listen"]:
		_play("Idle" if st != "listen" else "Idle_2_HeadLow", 0.3)   # äugt / sichert mit hohem Kopf, lauscht
	elif kind == "hare" and spd > 0.04:
		_play("Gallop", 0.2, clampf(spd / float(_stp[1]) * 1.6, 0.6, 2.4))   # der Hase hoppelt / springt immer
	elif spd > _stp[1] * 0.8 or (bool(a.fled) and spd > 1.0 * _stp[0] / SCHRITT[0]):
		_play("Gallop", 0.25, clampf(spd / float(_stp[1]), 0.6, 2.2))
	elif spd > 0.04:
		var sneak: bool = (kind == "cat" and spd < 0.9) or st == "stalk"
		_play("Walk", 0.3, clampf(spd / float(_stp[0]) * (1.25 if sneak else 1.0), 0.35, 2.6))
	else:
		var idle: String = str(a.idle_kind) if a.now_s() < float(a.idle_until) else ""
		if _hof and idle == "lie":
			idle = ""                                            # liegt mit erhobenem Kopf
		match idle:
			"sniff", "halt", "lie":
				_play("Idle_2_HeadLow", 0.4)
			"graze", "root", "dig":
				_play("Eating", 0.4)
			"look", "sit_up":
				_play("Idle", 0.4)
			_:
				_play("Idle_2", 0.5)
	# the basic shapes move body_root up / down (paws on the ground, lying, sitting): the model has its own legs - only
	# the leap of the deer stays; a stalking cat goes low (shorter legs: the body a little squashed)
	var br: Node3D = a.body_root
	var sy: float = maxf(0.01, br.scale.y)
	if not leap:
		holder.position.y = -br.position.y / sy
		holder.rotation.x = -br.rotation.x if not _hof else 0.0   # (der Steinbock neigt sich im Sprung, bergtal_erleben_a.gd)
	else:
		holder.position.y = 0.0
		holder.rotation.x = 0.0
	var low: float = 0.86 if (kind == "cat" and spd > 0.04 and spd < 0.9) or st == "stalk" else 1.0
	if st == "press":
		low = 0.72                                               # Hase: flach ins Gras gedrückt
	_tief = low
	_schwanz_k = move_toward(_schwanz_k, 0.2 if low < 0.95 or bool(a.fled) else 1.0, dt * 2.0)
	holder.scale = Vector3(einheit, einheit * lerpf(holder.scale.y / einheit, low, clampf(dt * 4.0, 0.0, 1.0)), einheit)
	if not _hocke.is_empty():                                   # Hase: sitzt in Ruhe gedrückt, hoppelt / springt sonst
		_hocke_k = move_toward(_hocke_k, 1.0 if spd <= 0.04 else 0.0, dt * 3.0)
		holder.position.y -= _hocke_k * float(HOCKE[kind]["senken"]) * einheit / maxf(0.01, sy)
	if lie > 0.0:                                              # liegen (actor.gd _lie_k): der Körper sinkt, die Beine falten sich
		if _hof:
			holder.position.y -= lie * float(meta["bein_y"]) * einheit * float(LIEGEN["senken"])
		else:
			holder.position.y -= lie * float(ARTEN[kind]["ruecken_m"]) * 0.5 / maxf(0.01, sy)
	_lie = lie
	# LOD: far away the pose is computed less often
	_lod_t -= dt
	if _lod_t <= 0.0:
		_lod_t = 0.5
		var d := 0.0
		if a.main != null and a.main.get("head") != null:
			d = (a.main.head.global_position as Vector3).distance_to(a.global_position)
			var vc = a.main.get("view_cam")
			if vc != null and (vc as Camera3D).current:
				d = minf(d, (vc as Camera3D).global_position.distance_to(a.global_position))
		_lod_n = 1 if d < 30.0 else (3 if d < 70.0 else 6)
		if _hof:
			var nz: Mesh = _grob if d > (GROB_AB if mi.mesh == _fein else GROB_AB - 2.0) else _fein
			if mi.mesh != nz:
				mi.mesh = nz
	_acc += dt
	_frame += 1
	if _frame % _lod_n == 0:
		ap.advance(_acc)
		_acc = 0.0
		if kind == "hedgehog":
			_igel_einrollen(curl)
		_haltung()
	_box_t -= dt
	if _box_t <= 0.0:
		_box_t = 0.2
		_update_box()


var _lie := 0.0


func _haltung() -> void:
	"""nach der Bewegung: Schwanz hoch (Katze), Beine gefaltet beim Liegen - Drehung um die Querachse des Knochens"""
	for e in _schwanz:
		var bi: int = e[0]
		sk.set_bone_pose_rotation(bi, sk.get_bone_pose_rotation(bi) * Quaternion(Vector3.RIGHT, float(e[1]) * _schwanz_k))
	if _hocke_k > 0.01:
		for e in _hocke:
			var hb2: int = e[0]
			sk.set_bone_pose_rotation(hb2, sk.get_bone_pose_rotation(hb2) * Quaternion(Vector3.RIGHT, float(e[1]) * _hocke_k))
	if _hof:
		if _lie > 0.01:
			hinlegen(sk, _liegen, _lie)
		if _schwanz_b >= 0 and a.tail != null:                 # die Kuh schlägt mit dem Schwanz (anim_tier.gd)
			sk.set_bone_pose_rotation(_schwanz_b, sk.get_bone_pose_rotation(_schwanz_b) * Quaternion(Vector3.FORWARD, clampf(float(a.tail.rotation.z), -0.9, 0.9)))
	elif _lie > 0.01:
		for e in _beine:
			var bi2: int = e[0]
			sk.set_bone_pose_rotation(bi2, sk.get_bone_pose_rotation(bi2) * Quaternion(Vector3.RIGHT, 0.75 * float(e[1]) * _lie))


static func liege_knochen(sk_: Skeleton3D, meta_: Dictionary) -> Array:
	"""[Knochen, Kind, Richtung] zum Liegen: die Vorderläufe so flach, dass das Vorderknie gerade am Boden liegt"""
	var aus: Array = []
	var senken: float = float(meta_["bein_y"]) * float(LIEGEN["senken"])
	for side: String in [".L", ".R"]:
		for e: Array in LIEGEN["knochen"]:
			var b0 := sk_.find_bone(str(e[0]) + side)
			var b1 := sk_.find_bone(str(e[1]) + side)
			if b0 < 0 or b1 < 0:
				continue
			var r: Vector3 = e[2]
			if e[0] == "FrontUpperLeg":
				var p0 := sk_.get_bone_global_rest(b0).origin
				var lang: float = maxf(0.01, p0.distance_to(sk_.get_bone_global_rest(b1).origin))
				var y := clampf((p0.y - senken - 0.06 * float(meta_["ruecken"])) / lang, 0.0, 0.8)
				r = Vector3(0.1, -y, sqrt(1.0 - y * y))
			aus.append([b0, b1, Vector3(r.x if side == ".L" else -r.x, r.y, r.z).normalized()])
	if str(meta_.get("art", "")) in ["kuh", "pferd"]:
		aus.append_array(_schwanz_knochen(sk_))
	return aus


static func _schwanz_knochen(sk_: Skeleton3D) -> Array:
	var aus: Array = []
	var b := sk_.find_bone("Tail3")
	for r: Vector3 in LIEGEN["schwanz"]:
		if b < 0 or sk_.get_bone_children(b).is_empty():
			break
		var kind_: int = sk_.get_bone_children(b)[0]
		aus.append([b, kind_, r.normalized()])
		b = kind_
	return aus


static func hinlegen(sk_: Skeleton3D, knochen: Array, k: float) -> void:
	"""jeden Knochen so drehen, dass er zum Kind in die gewünschte Richtung zeigt (k: 0 wie die Bewegung … 1 ganz)"""
	for e: Array in knochen:
		var g: Transform3D = sk_.get_bone_global_pose(e[0])
		var ist: Vector3 = (sk_.get_bone_global_pose(e[1]).origin - g.origin).normalized()
		var q := Quaternion.IDENTITY.slerp(Quaternion(ist, e[2]), k)
		var v: int = sk_.get_bone_parent(e[0])
		var vb := sk_.get_bone_global_pose(v).basis.get_rotation_quaternion() if v >= 0 else Quaternion.IDENTITY
		sk_.set_bone_pose_rotation(e[0], (vb.inverse() * q * g.basis.get_rotation_quaternion()).normalized())


func _igel_einrollen(k: float) -> void:
	"""0 = läuft … 1 = Stachelkugel: Kopf, Beine und Schwanz unter die Stacheln (Knochen klein)"""
	var s := Vector3.ONE * maxf(0.05, 1.0 - 0.95 * k)
	for bi in _igel_bones:
		sk.set_bone_pose_scale(bi, s)


func _update_box() -> void:
	"""«pose_aabb» (dataset.gd, vielfalt.gd): the box of the pose from the bones (space of the mesh), with a margin for fur,
	ears, snout and tail tip"""
	if sk == null:
		return
	if not _umriss.is_empty():                               # haeuser-3: genau, aus den äussersten Punkten der Haut (samt Hörnern und Ohren)
		var b0 := AABB(sk.get_bone_global_pose(_umriss[0][0]) * (_umriss[0][1] as PackedVector3Array)[0], Vector3.ZERO)
		for e: Array in _umriss:
			for p: Vector3 in sk.get_bone_global_pose(e[0]) * (e[1] as PackedVector3Array):
				b0 = b0.expand(p)
		mi.set_meta("pose_aabb", (mi.transform.affine_inverse() * b0 if mi.get_parent() == sk else b0).grow(0.033 / einheit))
		if _schatten != null:
			_schatten.set_meta("pose_aabb", mi.get_meta("pose_aabb"))
		return
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	var to_mi := mi.transform.affine_inverse() if mi.get_parent() == sk else Transform3D()
	for i in range(sk.get_bone_count()):
		var n := sk.get_bone_name(i)
		if n.begins_with("IK") or n.begins_with("Pole") or n.begins_with("FF"):
			continue
		if not _igel_bones.is_empty() and i in _igel_bones and sk.get_bone_pose_scale(i).x < 0.5:
			continue
		var p: Vector3 = to_mi * sk.get_bone_global_pose(i).origin
		lo = lo.min(p)
		hi = hi.max(p)
	if lo.x == INF:
		return
	var m := 0.065 / einheit                                 # ≈ 6.5 cm for fur, ears, snout, tail tip
	if kind == "hedgehog":
		m = 0.05 / einheit
	var box := AABB(lo - Vector3(m, m, m), hi - lo + Vector3(2 * m, 2 * m, 2 * m))
	box = box.merge(AABB(Vector3(box.position.x, minf(box.position.y, 0.0), box.position.z), Vector3(box.size.x, 0.01, box.size.z)))   # down to the paws
	mi.set_meta("pose_aabb", box)
