extends Node
## Gehäuse v5.1 am Gerät (Paket «real-gehaeuse», 01.11.2026): statt des dunklen Kastens zeigt der Simulator die
## vereinfachten echten Druckteile aus hardware/gehaeuse/ (Modell des Besitzers: v5.py / pantilt.py, vereinfacht mit decimate.py
## von werkzeuge/gehaeuse_bauen.py): res://inhalte/gehaeuse/gehaeuse.glb (Lite: gehaeuse_lite.glb, gröber, nur die äusseren
## Teile) + modelle.json (Gruppe, Farbe, Explosion, Prüfsumme der Quelle).
##   base  Unterteil, Deckel, Füsse, Buchsen – dreht nicht (eigener Knoten im rig auf der Höhe von main.head)
##   pan   Drehteller, Gabel, Arm 2, Lampen – hängen an main.head (Pan)
##   tilt  Kamerakopf, Seitendeckel, Kameras – hängen an main.head_pitch (Tilt)
## Ursprung der Modelle = Kippachse auf der Pan-Achse = main.head / main.head_pitch: die Kameras (cams[0], Wärmebild) und
## die Erkennung bleiben genau wo sie waren – nur das Bild des Geräts ändert sich. Der alte Kasten (main.head_box) bleibt im
## Code und erscheint wieder, wenn «Echtes Gehäuse» aus ist (Werkstatt, /control {"action": "werkstatt", "do": "real_case"}).
## Der Mast endet unter den Füssen; die Status-LED sitzt auf dem echten Kopfdach (Lage aus Gehäuse v5.2).
## Variante v5.2 (real-gehaeuse-v52, 01.11.2026): ist die Weitwinkel-Kamera «Im Gehäuse (v5.2)» oder «Unterteil vorne»
## montiert, zeigt die Szene das echte Unterteil v5.2 (Fenster, IR-Modul, Linse – modelle.json «variante» 5.2) statt v5.1;
## die Teile mit «ersetzt» blenden ihr Teil von v5.1 aus.
## real-abgleich-v52 (Wunsch des Besitzers 01.11.2026): v5.2 bleibt v5.2 – die Szene zeigt immer das Unterteil v5.2. Ist die
## Weitwinkel-Kamera am Kopf, am Mast (Szene) oder gar nicht montiert, sitzt der Blindstopfen 12 im Fenster (modelle.json
## «ohne»: "wide") und der Stopfen 19 im IR-Modul-Loch («ohne»: "irled"); Weitwinkel-Linse und IR-Modul sind dann nicht zu sehen. Farben aus bau.json «farben» (modelle.json):
## Kopfteil orange, Unterteil, Deckel, Zwischenboden, Füsse und Stopfen grau («grau», «grau_teile»).
## real-gehaeuse-v53 (02.11.2026): ist in «Bauen» das Gehäuse v5.3 gewählt (user://bau_mein.json), zeigt die Szene die Teile mit
## «variante» 5.3 (Unterteil, Deckel, Füsse in den Ecken, Akkuklappe) und blendet die ersetzten Teile aus; sonst bleibt es v5.2.
## sim-echte-kamera (Idee 4, 07.11.2026): die Linse des Weisslichts leuchtet, wenn es an ist; die IR-Lampe und das IR-Modul im
## Unterteil glimmen schwach dunkelrot (850 nm, fürs Auge kaum sichtbar). Sichtweiten: Normal = feine Teile bis LOD_M (ohne
## eigenen Schatten), dahinter die groben; den Schatten werfen immer die groben (nur Schatten); ab FAR_M nichts. Lite = nur grob.
## Weitwinkel «Kopf vorne / hinten»: ein kleines Modul auf dem Kopfdach (weitwinkel.gd setzt die Kamera dorthin, solange das
## echte Gehäuse zu sehen ist). Gerät 2 (device.gd) bekommt dasselbe Gehäuse (grob) über build_copy().
## sim-v7-geraet (Sim 3.108.0, Besitzer 19.12.2026 21:35 / 21:38 «Wie vorgeschlagen, so sei es», Ergänzung 21:39 / 21:40): im Spiel
## und in allen Szenen zeigt das Gerät jetzt das Gehäuse v7 Beta-2 (gehaeuse_v7_beta.glb fein, gehaeuse_v7_lite.glb grob, Daten
## geraet_v7.json von werkzeuge/gehaeuse_v7_beta.py --geraet); v5.2 / v5.3 erscheinen am Gerät nicht mehr (Dateien und Funktionen
## bleiben: Werkstatt 5.4, Tests). Sichtweiten wie bei v5 (Normal: fein bis LOD_M ohne eigenen Schatten, grob dahinter + Schatten,
## ab FAR_M nichts; Lite = nur grob). Die Teile hängen wie in werkstatt_kopf.gd: base fest, pan an main.head, tilt an main.head_pitch,
## um «verschiebung» verschoben, damit die Kippachse des Modells (Lager / Stift / Rohr) genau auf main.head_pitch liegt.
## Kopfkamera, Wärmebild, Weitwinkel (Fenster in der Stirnwand), Lampen und Status-LED sitzen dort, wo sie im v7-Modell sind
## (cam_off(), wide_case(), Lichter in den Linsen am Kopf: v7 hat den Lampenhalter am Kopf, er kippt von selbst mit).
## Regenhaube 42 + U-Teil 45 + Gummiband: eigener Schalter, ab Werk aus (Werkstatt «Regenhaube am Gerät in der Szene»,
## /control {"action": "werkstatt", "do": "regenhaube", "on": …}), gespeichert in user://gehaeuse.json wie «Echtes Gehäuse».
## Pan-Servo: v7 hat die FeeTech FT90M (280°) – mit v7 am Gerät ist sie der Standard (servo_typ.gd, solange keine eigene Wahl).

const Quality := preload("res://scripts/quality.gd")
const DIR := "res://inhalte/gehaeuse/"
const FILE := "user://gehaeuse.json"
const PETG := Color("#9a9ea3")                 # PETG-Grau (bau.json «farben.grau») – nur falls modelle.json «farben.grau» fehlt
const GRAU_ALT := ["tub", "tub52", "lid", "plug", "feet"]   # graue Teile, falls modelle.json «farben.grau_teile» fehlt
const MIT_WEIT := ["wide", "irled"]            # nur sichtbar, wenn die Weitwinkel-Kamera im Gehäuse sitzt
const LED_POS := Vector3(-0.008, 0.0305, -0.003)   # v5.2: Status-LED auf dem Kopfdach (Kipp-Koordinaten x 3, y 8, Dach z 29 mm)
const LED_SCALE := 0.2                         # Diffusor Ø 14 mm statt des grossen Auges auf dem Kasten
# sim-echte-kamera (Idee 4, 07.11.2026): Sichtweiten und Leuchten
const LOD_M := 6.0                             # Normal: die feinen Teile bis 6 m, dahinter die groben (gehaeuse_lite.glb)
const FAR_M := 150.0                           # weiter weg ist das Gerät kleiner als ein Bildpunkt: nicht zeichnen
# leuchtende Teile: [Grundfarbe aus, Farbe des Leuchtens]
const GLOW := {"lens_w": [Color("#e9e4c8"), Color(1.0, 0.95, 0.82)], "lens_ir": [Color("#3a1010"), Color(0.6, 0.03, 0.02)],
		"irled": [Color("#3a1010"), Color(0.6, 0.03, 0.02)]}
const GLOW_WHITE := 8.0                        # Weisslicht nachts (die Linse ist das Hellste im Bild)
const GLOW_WHITE_DAY := 2.5                    # am Tag
const GLOW_IR := 0.35                          # 850 nm: das Auge sieht nur ein schwaches dunkelrotes Glimmen
# Weitwinkel-Modul (Camera Module 3 Wide, 25 × 24 mm) auf dem Kopfdach, wenn es «Kopf vorne / hinten» montiert ist
const WMOD_FRONT := Vector3(0.0, 0.0445, -0.030)
const WMOD_REAR := Vector3(0.0, 0.0445, 0.016)
# gaeste-licht (Besitzer 21.11.2026): die Lampen (Weisslicht, IR) und ihre Linsen hängen am Drehteller (modelle.json «gruppe»
# pan) und kippten bisher nicht mit dem Kopf - der Scheinwerfer zeigte nur in die Schwenk-Richtung. Jetzt hängen sie an einem
# eigenen Drehpunkt in ihrer Mitte (lamp_pivot), der jedes Bild so kippt wie main.head_pitch (lamp_follow), und das Licht der
# Szene (main.white_light / ir_light) sitzt in der Linse und kippt mit. Ohne echtes Gehäuse wie bisher am head_pitch.
const LAMP_IDS := ["lamp1", "lamp2", "lens_w", "lens_ir"]
# sim-v7-geraet: das Gerät v7 Beta-2 (Daten von werkzeuge/gehaeuse_v7_beta.py --geraet)
const GERAET := "geraet_v7.json"
const MODELL7 := "gehaeuse_v7_beta_modell.json"
# sim-gehaeuse-ebene (Sim 3.111.0, Besitzer 20.12.2026 «Eigenes Gehäuse ausblenden», «Nein, nur Kopfkamera»): die Teile des
# Gehäuses liegen auf einer eigenen Render-Ebene (nicht mehr Ebene 1). Die Kopfkamera des eigenen Geräts lässt genau diese Ebene
# weg (sie sah beim Blick nach unten ins Gehäuse hinein); alle anderen Kameras (Weitwinkel, Fenster, Fotos …) sehen beide Ebenen.
# Schatten wirft das Gehäuse weiter (die Kameramaske blendet nur das Bild aus, nicht den Schatten).
const CASE_LAYER := 256                        # Gehäuse von Gerät 1 (main.gd: Kopfkamera cams[0] ohne diese Ebene)
const CASE2_LAYER := 512                       # Gehäuse von Gerät 2 (device.gd: dessen Kopfkamera ohne diese Ebene)
const CASE_LAYERS := CASE_LAYER | CASE2_LAYER  # = main.CASE_LAYERS: alle anderen Kameras
const CAM_ALT := [Vector3(0, 0.0, -0.13), Vector3.ZERO, Vector3(0.12, 0.0, -0.12)]   # ohne Gehäuse: vor dem Kasten (wie bisher)

var main
var on := true                                 # gespeichert (user://gehaeuse.json)
var ok := false                                # Modelle geladen
var why := ""                                  # warum nicht (Diagnose)
var man := {}
var lite := false
var tris := 0
var _base: Node3D
var _nodes: Array = []                         # [Node3D-Gruppenknoten] base / pan / tilt
var _led_keep = null                           # [position, scale] der Status-LED vorher
var v52 := true                                # zeigt die Szene v5.2? (immer, real-abgleich-v52)
var weit := false                              # Weitwinkel-Kamera im Gehäuse (sonst Blindstopfen 12 im Fenster)
var v53 := false                               # zeigt die Szene v5.3? (Wahl «Gehäuse» in Bauen / Werkstatt, sonst v5.2)
var lists := {}                                # sim-echte-kamera: die Teile nach Rolle (place_parts), alle Sätze (fein, grob, Schatten)
var mats := {}
var lod := false                               # Normal: feine Teile in der Nähe, grobe dahinter (LOD_M)
var tris_lod := 0
var glow_on := {"white": false, "ir": false, "ir_wide": false}
var wmod: Node3D                               # sim-echte-kamera: Weitwinkel-Modul am Kopf (Halterung «Kopf vorne / hinten»)
var lamp: Node3D                               # gaeste-licht: Drehpunkt der Lampen (kippt wie main.head_pitch)
var _light_home := {}                          # gaeste-licht: wo die Lichter ohne Gehäuse hängen {name: [parent, position]}
var G7 := {}                                   # sim-v7-geraet: geraet_v7.json
const KABEL = preload("res://scripts/gehaeuse_kabel.gd")
var kabel_an := true                           # gehaeuse-5 (Besitzer 30.12.2026): Kabel am Kopf, biegen sich mit (gespeichert, ab Werk an)
var kabel = null                               # gehaeuse_kabel.gd; nur am ersten Gerät und nicht bei «Lite»
var regen := false                             # Regenhaube 42 + U-Teil 45 + Gummiband am Gerät (gespeichert, ab Werk aus)
var led_pos := LED_POS                         # Status-LED (v7: auf dem Diffusor 14 am Deckel des Lampenhalters)


func _ready() -> void:
	var d = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
	if typeof(d) == TYPE_DICTIONARY and d.has("on"):
		on = bool(d["on"])
	if typeof(d) == TYPE_DICTIONARY and d.has("regen"):
		regen = bool(d["regen"])
	if typeof(d) == TYPE_DICTIONARY and d.has("kabel"):
		kabel_an = bool(d["kabel"])
	call_deferred("build")


static func manifest() -> Dictionary:
	var p := DIR + "modelle.json"
	if not FileAccess.file_exists(p):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if typeof(d) == TYPE_DICTIONARY else {}


static func load_parts(file: String) -> Dictionary:
	"""GLB zur Laufzeit lesen (GLTFDocument, ohne Import): {Teil-id: MeshInstance3D} (noch ohne Eltern)"""
	var out := {}
	var path := DIR + file
	if not FileAccess.file_exists(path):
		return out
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if doc.append_from_file(path, st) != OK:
		return out
	var root: Node = doc.generate_scene(st)
	if root == null:
		return out
	var stack: Array = [root]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for c in n.get_children():
			stack.append(c)
		if n is MeshInstance3D:
			var mi := n as MeshInstance3D
			var key := str(mi.name)
			if mi.get_parent() != null and mi.mesh == null:
				continue
			out[key] = mi
	for k in out:
		var mi: MeshInstance3D = out[k]
		var t := mi.global_transform if mi.is_inside_tree() else mi.transform
		mi.get_parent().remove_child(mi)
		mi.transform = t
	root.free()
	return out


func build() -> void:
	"""sim-v7-geraet: das Gerät v7 Beta-2 (vorher v5.2 / v5.3 mit gehaeuse.glb); fehlt etwas, bleibt der Kasten (main.head_box)"""
	if main == null or main.head == null or main.head_pitch == null:
		why = "no_head"
		return
	G7 = geraet()
	man = modell7()
	if G7.is_empty() or man.is_empty():
		why = "no_manifest"
		return
	lite = Quality.lite()
	var mg := load_v7(str(G7["grob"]["datei"]), G7)
	var mf := {} if lite else load_v7(str(G7["fein"]["datei"]), G7)
	if mg.is_empty() and mf.is_empty():
		why = "glb_unreadable"
		return
	_base = Node3D.new()
	_base.name = "GehaeuseUnterteil"
	main.rig.add_child(_base)
	var pan := Node3D.new()
	pan.name = "GehaeusePan"
	main.head.add_child(pan)
	var tilt := Node3D.new()
	tilt.name = "GehaeuseTilt"
	main.head_pitch.add_child(tilt)
	_nodes = [_base, pan, tilt]
	mats = materials7(man)
	# wie v5: Lite = nur die groben Teile (mit Schatten); Normal = die feinen bis LOD_M (ohne eigene Schatten), dahinter die groben,
	# und die groben werfen auch in der Nähe den Schatten (nur Schatten)
	var L: Dictionary
	if lite or mf.is_empty():
		L = place_v7(G7, man, mg, _base, pan, tilt, mats, true, 0.0, FAR_M, GeometryInstance3D.SHADOW_CASTING_SETTING_ON)
	else:
		L = place_v7(G7, man, mf, _base, pan, tilt, mats, false, 0.0, LOD_M, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		if not mg.is_empty():
			var far := place_v7(G7, man, mg, _base, pan, tilt, mats, true, LOD_M, FAR_M, GeometryInstance3D.SHADOW_CASTING_SETTING_ON)
			var sh := place_v7(G7, man, mg, _base, pan, tilt, mats, true, 0.0, LOD_M, GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY, true)
			lod = true
			for k in ["alle", "regen"]:
				(L[k] as Array).append_array(far[k])
				(L[k] as Array).append_array(sh[k])
			tris_lod = int(far["tris"])
		else:
			for mi in L["alle"]:
				(mi as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	lists = L
	tris = int(L["tris"])
	if not lite:                                   # bis LOD_M wie die feinen Teile; «verschiebung» wie load_v7
		kabel = KABEL.new()
		if not kabel.bau(_base, pan, v3(G7.get("verschiebung"), Vector3.ZERO), CASE_LAYER, LOD_M):
			kabel = null
	led_pos = v3(G7.get("status_led"), LED_POS)
	lamp = null                                    # v7: die Lampen sitzen im Lampenhalter am Kopf (Gruppe tilt) und kippen mit
	ok = true
	apply()


# ---- sim-v7-geraet ---------------------------------------------------------------------------------------------------------
static func geraet() -> Dictionary:
	"""geraet_v7.json (werkzeuge/gehaeuse_v7_beta.py --geraet): Teile, Dateien, Lage von Kameras / Lampen / LED"""
	var p := DIR + GERAET
	if not FileAccess.file_exists(p):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if typeof(d) == TYPE_DICTIONARY and d.get("grob") is Dictionary and d.get("teile") is Array else {}


static func modell7() -> Dictionary:
	var p := DIR + MODELL7
	if not FileAccess.file_exists(p):
		return {}
	var d = JSON.parse_string(FileAccess.get_file_as_string(p))
	return d if typeof(d) == TYPE_DICTIONARY else {}


static func v3(a, dflt: Vector3) -> Vector3:
	if a is Array and (a as Array).size() == 3:
		return Vector3(float(a[0]), float(a[1]), float(a[2]))
	return dflt


static func load_v7(file: String, g: Dictionary) -> Dictionary:
	"""die Teile eines v7-Modells, um «verschiebung» verschoben (Kippachse des Modells = Ursprung = main.head_pitch)"""
	var ms := load_parts(file)
	var sh := v3(g.get("verschiebung"), Vector3.ZERO)
	for k in ms:
		(ms[k] as MeshInstance3D).position += sh
	return ms


static func materials7(m: Dictionary) -> Dictionary:
	"""die Farben aus dem v7-Modell (wie die Werkstatt: «farbe» je Teil) und die leuchtenden Linsen (GLOW)"""
	var by := {}
	var out := {"teil": {}, "glow": {}}
	for e in m.get("teile", []):
		var id := str(e.get("id", ""))
		if GLOW.has(id):
			continue
		var col := str(e.get("farbe", "#9a9ea3"))
		if not by.has(col):
			var sm := StandardMaterial3D.new()
			sm.albedo_color = Color.from_string(col, PETG)
			sm.roughness = 0.55
			sm.cull_mode = BaseMaterial3D.CULL_DISABLED
			by[col] = sm
		out["teil"][id] = by[col]
	for id in GLOW:
		var gl: Array = GLOW[id]
		var gm := StandardMaterial3D.new()
		gm.albedo_color = gl[0]
		gm.roughness = 0.25
		gm.emission_enabled = true
		gm.emission = gl[1]
		gm.emission_energy_multiplier = 0.0
		out["glow"][id] = gm
	return out


static func place_v7(g: Dictionary, m: Dictionary, ms: Dictionary, base: Node3D, pan: Node3D, tilt: Node3D, mt: Dictionary,
		coarse: bool, r0: float, r1: float, shadow: int, copy := false, lay := CASE_LAYER) -> Dictionary:
	"""die Teile des Geräts (geraet_v7.json «teile» + «regenhaube») an base / pan / tilt; Antwort: {alle, regen, glow, tris}"""
	var L := {"alle": [], "regen": [], "glow": {}, "tris": 0}
	var grp := {}
	var dr := {}
	for e in m.get("teile", []):
		grp[str(e.get("id", ""))] = str(e.get("gruppe", "base"))
		dr[str(e.get("id", ""))] = int(e.get("dreiecke", 0))
	var dg: Dictionary = g.get("dreiecke_grob", {})
	var hood: Array = g.get("regenhaube", [])
	var glow: Dictionary = mt.get("glow", {})
	for id in (g.get("teile", []) as Array) + hood:
		if not ms.has(id):
			continue
		var mi: MeshInstance3D = ms[id]
		if copy:
			var c := MeshInstance3D.new()
			c.mesh = mi.mesh
			c.transform = mi.transform
			mi = c
		mi.name = ("geh_" + id) + ("_lod" if coarse and r0 > 0.0 else ("_schatten" if copy else ""))
		mi.layers = lay                                 # sim-gehaeuse-ebene: eigene Ebene (die eigene Kopfkamera sieht sie nicht)
		if glow.has(id):
			mi.material_override = glow[id]
			if not copy:
				L["glow"][id] = glow[id]
		elif (mt.get("teil", {}) as Dictionary).has(id):
			mi.material_override = mt["teil"][id]
		mi.cast_shadow = shadow
		mi.visibility_range_begin = r0
		mi.visibility_range_end = r1
		var gr := str(grp.get(id, "base"))
		(pan if gr == "pan" else (tilt if gr == "tilt" else base)).add_child(mi)
		L["regen" if id in hood else "alle"].append(mi)
		if not id in hood:
			L["tris"] = int(L["tris"]) + (int(dg.get(id, 0)) if coarse else int(dr.get(id, 0)))
	if not copy:
		for k in ms:                                    # what was not used
			if (ms[k] as MeshInstance3D).get_parent() == null:
				(ms[k] as MeshInstance3D).free()
	return L


static func show_regen(L: Dictionary, v: bool) -> void:
	for mi in L.get("regen", []):
		if is_instance_valid(mi):
			(mi as Node3D).visible = v


func v7() -> bool:
	"""zeigt das Gerät gerade v7 (statt des Kastens)?"""
	return on and ok


func cam_off(i: int) -> Vector3:
	"""wo eine Kamera am Kopf sitzt (Kipp-Koordinaten): 0 Kopfkamera, 2 Wärmebild – v7 aus dem Modell, sonst wie bisher"""
	if v7():
		if i == 0:
			return v3(G7.get("kamera"), CAM_ALT[0])
		if i == 2:
			return v3(G7.get("waermebild"), CAM_ALT[2])
	return CAM_ALT[i] if i >= 0 and i < CAM_ALT.size() else Vector3.ZERO


static func cam_off_g(g: Dictionary, i: int, real: bool) -> Vector3:
	"""dasselbe für Gerät 2 (device.gd)"""
	if real and i == 0:
		return v3(g.get("kamera"), CAM_ALT[0])
	if real and i == 2:
		return v3(g.get("waermebild"), CAM_ALT[2])
	return CAM_ALT[i]


func wide_case():
	"""Weitwinkel «Im Gehäuse» / «Unterteil vorne»: [Linse (Kipp-Koordinaten ohne Neigung), Neigung °, IR-Modul neben der Linse]
	aus dem v7-Modell; null = ohne v7 (weitwinkel.gd nimmt dann seine Werte von v5.2)"""
	if not v7() or not G7.has("weitwinkel"):
		return null
	return [v3(G7["weitwinkel"], Vector3.ZERO), float(G7.get("weitwinkel_neigung_grad", -12.0)), v3(G7.get("ir_weitwinkel"), Vector3(-0.026, 0, 0))]


func set_regen(v: bool) -> void:
	regen = v
	_save()
	apply()


func set_kabel(v: bool) -> void:
	kabel_an = v
	_save()
	apply()


func _save() -> void:
	var f := FileAccess.open(FILE, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify({"on": on, "regen": regen, "kabel": kabel_an}))


static func materials(m: Dictionary) -> Dictionary:
	"""die Materialien des Geräts: PETG-Grau, Kopf-Orange (bau.json «farben» über modelle.json) und die leuchtenden Teile
	(sim-echte-kamera): Linse Weisslicht, Linse IR-Lampe, IR-Modul im Unterteil – je ein eigenes Material, das leuchtet"""
	var fb: Dictionary = m.get("farben", {})                 # Wunsch des Besitzers 01.11.2026: Kopfteil in MoveEye-Orange, Rest grau
	var petg := StandardMaterial3D.new()
	petg.albedo_color = Color.from_string(str(fb.get("grau", "")), PETG) if str(fb.get("grau", "")) != "" else PETG
	petg.roughness = 0.55
	petg.cull_mode = BaseMaterial3D.CULL_DISABLED
	var orange := StandardMaterial3D.new()
	orange.albedo_color = Color.from_string(str(fb.get("kopf", "#f59a4a")), Color("#f59a4a"))
	orange.roughness = 0.55
	orange.cull_mode = BaseMaterial3D.CULL_DISABLED
	var glow := {}
	for id in GLOW:
		var g: Array = GLOW[id]
		var gm := StandardMaterial3D.new()
		gm.albedo_color = g[0]
		gm.roughness = 0.25
		gm.emission_enabled = true
		gm.emission = g[1]
		gm.emission_energy_multiplier = 0.0
		glow[id] = gm
	return {"petg": petg, "orange": orange, "glow": glow, "kopf": fb.get("kopf_teile", []), "grau": fb.get("grau_teile", GRAU_ALT)}


static func place_parts(m: Dictionary, ms: Dictionary, base: Node3D, pan: Node3D, tilt: Node3D, mt: Dictionary, coarse: bool,
		r0: float, r1: float, shadow: int, copy := false) -> Dictionary:
	"""die äusseren Teile aus ms an base / pan / tilt hängen (Farben, Sichtweite r0..r1 m, Schatten); copy = die Meshes
	stammen aus einem anderen Satz, der schon hängt (nur neue Knoten, gleiche Meshes). Antwort: die Listen für show_variant()"""
	var L := {"alle": [], "mit_weit": [], "ohne_weit": [], "v53": [], "v52": [], "v51": [], "ers53": [], "glow": {}, "tris": 0}
	var repl := {}                                 # ersetztes Teil -> Variante des ersetzenden Teils ("5.2" / "5.3")
	for e in m.get("teile", []):
		if str(e.get("ersetzt", "")) != "":
			repl[str(e["ersetzt"])] = str(e.get("variante", "5.2"))
	var kopf: Array = mt.get("kopf", [])
	var grau: Array = mt.get("grau", GRAU_ALT)
	var glow: Dictionary = mt.get("glow", {})
	for e in m.get("teile", []):
		var id := str(e.get("id", ""))
		if not bool(e.get("aussen", false)) or not ms.has(id):
			continue
		var mi: MeshInstance3D = ms[id]
		if copy:
			var c := MeshInstance3D.new()
			c.mesh = mi.mesh
			c.transform = mi.transform
			mi = c
		mi.name = ("geh_" + id) + ("_lod" if coarse and r0 > 0.0 else ("_schatten" if copy else ""))
		mi.layers = 1
		if glow.has(id):
			mi.material_override = glow[id]
			if not copy:
				L["glow"][id] = glow[id]
		elif id in kopf:
			mi.material_override = mt["orange"]
		elif id in grau:
			mi.material_override = mt["petg"]
		mi.cast_shadow = shadow
		mi.visibility_range_begin = r0
		mi.visibility_range_end = r1
		var grp := str(e.get("gruppe", "base"))
		var par: Node3D = pan if grp == "pan" else (tilt if grp == "tilt" else base)
		par.add_child(mi)
		L["alle"].append(mi)
		if id in MIT_WEIT:
			L["mit_weit"].append(mi)
		elif str(e.get("ohne", "")) in MIT_WEIT:     # 12 Blindstopfen (ohne Weitwinkel), 19 Stopfen (ohne IR-Modul)
			L["ohne_weit"].append(mi)
		elif str(e.get("variante", "")) == "5.3":
			L["v53"].append(mi)
		elif str(e.get("variante", "")) == "5.2":
			L["v52"].append(mi)
		elif repl.has(id) and repl[id] != "5.3":
			L["v51"].append(mi)
		if repl.get(id, "") == "5.3":
			L["ers53"].append(mi)
		L["tris"] = int(L["tris"]) + int(e.get("dreiecke_lite" if coarse else "dreiecke", 0))
	if not copy:
		for k in ms:                                    # what was not used
			if (ms[k] as MeshInstance3D).get_parent() == null:
				(ms[k] as MeshInstance3D).free()
	return L


static func show_variant(L: Dictionary, with_wide: bool, show52: bool, show53: bool) -> void:
	"""welche Teile zu sehen sind: Weitwinkel-Linse + IR-Modul oder Stopfen, v5.1 / v5.2 / v5.3"""
	for mi in L.get("mit_weit", []):
		if is_instance_valid(mi):
			(mi as Node3D).visible = with_wide
	for mi in L.get("ohne_weit", []):
		if is_instance_valid(mi):
			(mi as Node3D).visible = not with_wide
	for mi in L.get("v52", []):
		if is_instance_valid(mi):
			(mi as Node3D).visible = show52
	for mi in L.get("v51", []):
		if is_instance_valid(mi):
			(mi as Node3D).visible = not show52
	for mi in L.get("v53", []):
		if is_instance_valid(mi):
			(mi as Node3D).visible = show53
	for mi in L.get("ers53", []):
		if is_instance_valid(mi) and show53:
			(mi as Node3D).visible = false


static func set_glow(L: Dictionary, white: bool, ir: bool, ir_wide: bool, dark: bool) -> void:
	"""sim-echte-kamera: Weisslicht = die Linse leuchtet hell; IR (850 nm) = fürs Auge nur ein schwaches dunkelrotes Glimmen"""
	var g: Dictionary = L.get("glow", {})
	var want := {"lens_w": (GLOW_WHITE if dark else GLOW_WHITE_DAY) if white else 0.0,
			"lens_ir": GLOW_IR if ir else 0.0, "irled": GLOW_IR if ir_wide else 0.0}
	for id in g:
		var gm: StandardMaterial3D = g[id]
		var e := float(want.get(id, 0.0))
		if gm.emission_energy_multiplier != e:
			gm.emission_energy_multiplier = e


static func build_copy(rig: Node3D, head: Node3D, pitch: Node3D) -> Dictionary:
	"""das Gerät v7 (grobe Teile) an einem weiteren Gerät (device.gd, Gerät 2): {ok, base, nodes, lists, tris, drop, g}"""
	var g := geraet()
	var m := modell7()
	if g.is_empty() or m.is_empty():
		return {"ok": false, "why": "no_manifest"}
	var ms := load_v7(str(g["grob"]["datei"]), g)
	if ms.is_empty():
		return {"ok": false, "why": "glb_unreadable"}
	var b := Node3D.new()
	b.name = "GehaeuseUnterteil"
	rig.add_child(b)
	var pan := Node3D.new()
	pan.name = "GehaeusePan"
	head.add_child(pan)
	var tilt := Node3D.new()
	tilt.name = "GehaeuseTilt"
	pitch.add_child(tilt)
	var L := place_v7(g, m, ms, b, pan, tilt, materials7(m), true, 0.0, FAR_M, GeometryInstance3D.SHADOW_CASTING_SETTING_ON,
			false, CASE2_LAYER)                        # sim-gehaeuse-ebene: Ebene von Gerät 2
	show_regen(L, false)                               # Gerät 2: ohne Regenhaube
	return {"ok": true, "base": b, "nodes": [b, pan, tilt], "lists": L, "tris": int(L["tris"]), "lamp": null, "g": g,
			"drop": float(g.get("kippachse_ueber_boden_m", 0.1623))}


func set_on(v: bool) -> void:
	on = v
	_save()
	apply()


func drop() -> float:
	"""Kippachse über der Unterseite der Füsse (m) – so weit unter main.head endet der Mast (v7: geraet_v7.json)"""
	return float(G7.get("kippachse_ueber_boden_m", 0.1623))


static func wide_in_case(m) -> bool:
	"""zeigt die Szene das Unterteil v5.2? – Weitwinkel «Im Gehäuse (v5.2)» oder «Unterteil vorne» (weitwinkel.gd)"""
	var w = m.get("weit") if m != null else null
	return w != null and str(w.get("mount")) in ["case", "base"]


static func gewaehlt_v53() -> bool:
	"""real-gehaeuse-v53: zeigt die Szene v5.3? Die Wahl in «Bauen» (Werkstatt, user://bau_mein.json), sonst der Standard aus bau.json."""
	var p := "user://bau_mein.json"
	var d = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else null
	if d is Dictionary and d.get("var") is Dictionary and str((d["var"] as Dictionary).get("gehaeuse", "")) != "":
		return str((d["var"] as Dictionary)["gehaeuse"]) == "v53"     # die eigene Wahl bleibt
	var std: Dictionary = (load("res://scripts/werkstatt_daten.gd").BAU as Dictionary).get("variante_standard", {})
	return str(std.get("gehaeuse", "")) == "v53"                       # Standard (bau.json, ab 02.11.2026 v5.3)


func apply() -> void:
	var real := on and ok
	for n in _nodes:
		if is_instance_valid(n):
			(n as Node3D).visible = real
	v52 = false                                     # sim-v7-geraet: am Gerät nur noch v7 (v5.2 / v5.3 nicht mehr)
	v53 = false
	weit = wide_in_case(main)
	show_regen(lists, real and regen)
	if kabel != null:
		kabel.zeige(real and kabel_an)
	if main.get("head_box") != null:
		main.head_box.visible = not real
	if wmod != null and not real:
		wmod.visible = false
	if not real:
		main.set_mast(main.mast_h)
	_lights_place(real)
	var sl = main.get("statusled")
	if sl != null and sl.get("_rig") != null and is_instance_valid(sl._rig):
		var rg: Node3D = sl._rig
		if real:
			if _led_keep == null:
				_led_keep = [rg.position, rg.scale]
			rg.position = led_pos
			rg.scale = Vector3.ONE * LED_SCALE
		elif _led_keep != null:
			rg.position = _led_keep[0]
			rg.scale = _led_keep[1]
			_led_keep = null


func _process(_dt: float) -> void:
	if not (on and ok) or main.head == null:
		return
	if is_instance_valid(_base):
		_base.position = main.head.position             # the lower part does not pan: in the rig, at the height of the head
	var pole: MeshInstance3D = main.mast_pole
	if pole != null:
		var L := maxf(0.01, main.mast_h - drop() - float(main.mast_foot))   # 20.12.2026: 6 Räder - die Stange steht auf dem Rumpf
		pole.scale = Vector3(1, L, 1)
		pole.position = Vector3(0, -drop() - L / 2.0, 0)
	var sl = main.get("statusled")
	if _led_keep == null and sl != null and sl.get("_rig") != null and is_instance_valid(sl._rig):
		apply()                                       # the LED is built later than the case
	lamp_follow(lamp, main.head_pitch)
	if kabel != null and kabel_an:
		kabel.stelle(-rad_to_deg(main.head.rotation.y), rad_to_deg(main.head_pitch.rotation.x), regen)
	_glow_tick()
	_wmod_tick()


func _glow_tick() -> void:
	"""sim-echte-kamera: die Lampen am Kopf leuchten, wenn sie an sind (Weisslicht: das echte Licht der Szene; IR: ir_on())"""
	var w: bool = main.white_light != null and main.white_light.light_energy > 0.0
	var ir: bool = main.ir_on()
	var iw: bool = main.weit != null and main.weit.has_method("ir_wide_on") and main.weit.ir_wide_on() and wide_in_case(main)
	glow_on = {"white": w, "ir": ir, "ir_wide": iw}
	set_glow(lists, w, ir, iw, main.is_dark())


static func _lamp_id(n: String) -> String:
	for id in LAMP_IDS:
		if n == "geh_" + id or n.begins_with("geh_" + id + "_"):
			return id
	return ""


static func lamp_pivot(pan: Node3D) -> Node3D:
	"""gaeste-licht: ein Knoten in der Mitte der Lampen am Drehteller; die Lampen und Linsen (alle Sätze: fein, grob, Schatten)
	hängen danach an ihm, an derselben Stelle. Meta «lens_w» / «lens_ir» = Mitte der Linse im Knoten (dort sitzt das Licht).
	null, wenn es keine Lampen gibt."""
	if pan == null:
		return null
	var mis: Array = []
	for c in pan.get_children():
		if c is MeshInstance3D and _lamp_id(str(c.name)) != "":
			mis.append(c)
	if mis.is_empty():
		return null
	var box := AABB()
	var lens := {}
	var first := true
	for mi in mis:
		var a: AABB = (mi as MeshInstance3D).transform * (mi as MeshInstance3D).get_aabb()
		box = a if first else box.merge(a)
		first = false
		var id := _lamp_id(str(mi.name))
		if id.begins_with("lens_"):
			lens[id] = a if not lens.has(id) else (lens[id] as AABB).merge(a)
	var pv := Node3D.new()
	pv.name = "GehaeuseLampe"
	pv.position = box.get_center()
	pan.add_child(pv)
	for mi in mis:
		var tf: Transform3D = (mi as Node3D).transform
		pan.remove_child(mi)
		pv.add_child(mi)
		(mi as Node3D).transform = Transform3D(tf.basis, tf.origin - pv.position)
	for id in lens:
		pv.set_meta(id, (lens[id] as AABB).get_center() - pv.position)
	return pv


static func lamp_follow(pv: Node3D, pitch: Node3D) -> void:
	"""gaeste-licht: die Lampen kippen wie der Kopf (dieselbe Neigung wie die Kamera: main.head_pitch)"""
	if pv != null and pitch != null and is_instance_valid(pv):
		pv.rotation.x = pitch.rotation.x


static func light_to(l: Node3D, parent: Node3D, pos: Vector3) -> void:
	if l == null or parent == null:
		return
	if l.get_parent() != parent:
		if l.get_parent() != null:
			l.get_parent().remove_child(l)
		parent.add_child(l)
	l.position = pos
	l.rotation = Vector3.ZERO


func _lights_place(real: bool) -> void:
	"""gaeste-licht: mit echtem Gehäuse sitzen Weiss- und IR-Licht in ihren Linsen (kippen mit den Lampen), sonst wie bisher"""
	for nm in ["white_light", "ir_light"]:
		var l = main.get(nm)
		if l == null:
			continue
		if not _light_home.has(nm):
			_light_home[nm] = [l.get_parent(), l.position]
		var id := "lens_w" if nm == "white_light" else "lens_ir"
		var g7 := "lampe_weiss" if nm == "white_light" else "lampe_ir"
		if real and G7.has(g7):                        # sim-v7-geraet: in der Linse am Lampenhalter (kippt mit dem Kopf)
			light_to(l, main.head_pitch, v3(G7[g7], Vector3.ZERO) + Vector3(0, 0, -0.01))
		elif real and lamp != null and lamp.has_meta(id):
			light_to(l, lamp, lamp.get_meta(id) + Vector3(0, 0, -0.01))
		elif _light_home[nm][0] != null:
			light_to(l, _light_home[nm][0], _light_home[nm][1])


static func head_mount_pos(rear: bool) -> Vector3:
	"""Weitwinkel «Kopf vorne / hinten»: ein Modul auf dem Kopfdach (v7: Dach auf derselben Höhe, über der Kopfkamera x −5 mm)"""
	return (WMOD_REAR if rear else WMOD_FRONT) + Vector3(-0.005, 0, 0)


func _wmod_tick() -> void:
	"""das Weitwinkel-Modul am Kopf: dort, wo cams[1] ist (weitwinkel.gd), nur bei «Kopf vorne / hinten»"""
	var wt = main.weit
	var want: bool = wt != null and wt.has_method("on_head") and wt.on_head()
	if not want:
		if wmod != null:
			wmod.visible = false
		return
	if wmod == null:
		wmod = Node3D.new()
		wmod.name = "WeitwinkelModul"
		wmod.top_level = true
		add_child(wmod)
		var pcb := MeshInstance3D.new()
		pcb.mesh = BoxMesh.new()
		(pcb.mesh as BoxMesh).size = Vector3(0.025, 0.024, 0.004)
		pcb.position = Vector3(0, 0, 0.009)
		var pm := StandardMaterial3D.new()
		pm.albedo_color = Color("#b33333")            # wie «wide» in modelle.json
		pcb.material_override = pm
		pcb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		wmod.add_child(pcb)
		var hold := MeshInstance3D.new()              # Halterung (Kopf-Orange)
		hold.mesh = BoxMesh.new()
		(hold.mesh as BoxMesh).size = Vector3(0.029, 0.028, 0.008)
		hold.position = Vector3(0, 0, 0.015)
		hold.material_override = mats.get("orange", main.mat(Color("#f59a4a")))
		hold.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		wmod.add_child(hold)
		var lens := MeshInstance3D.new()
		var cy := CylinderMesh.new()
		cy.top_radius = 0.0045
		cy.bottom_radius = 0.0055
		cy.height = 0.007
		cy.radial_segments = 12
		cy.rings = 1
		lens.mesh = cy
		lens.rotation.x = PI / 2.0
		lens.position = Vector3(0, 0, 0.004)
		lens.material_override = main.mat(Color(0.05, 0.05, 0.06))
		lens.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		wmod.add_child(lens)
		for c in wmod.get_children():
			(c as GeometryInstance3D).visibility_range_end = 40.0
			(c as GeometryInstance3D).layers = CASE_LAYER    # sim-gehaeuse-ebene: gehört zum Gerät (Kopfkamera sieht es nicht)
	wmod.visible = on and ok
	wmod.global_transform = main.cams[1].global_transform


func info() -> Dictionary:
	var hp: Vector3 = main.head.global_position if main.head != null and main.head.is_inside_tree() else Vector3.ZERO
	return {"on": on, "ok": ok, "why": why, "lite": lite, "tris": tris, "version": "v7-beta-2" if ok else "", "modell": "v7" if ok else "",
			"regen": regen, "regen_sichtbar": v7() and regen, "kabel": kabel_an, "kabel_sichtbar": kabel != null and v7() and kabel.sichtbar(), "drop": snappedf(drop(), 0.0001), "v52": v52, "v53": v53, "weit": weit,
			"lod": lod, "tris_lod": tris_lod, "glow": glow_on, "wmod": wmod != null and wmod.visible,
			"lamp_tilt": snappedf(rad_to_deg(lamp.rotation.x), 0.1) if lamp != null else null,
			"head_pos": [snappedf(hp.x, 0.001), snappedf(hp.y, 0.001), snappedf(hp.z, 0.001)],
			"glb_sha256": str(man.get("glb_sha256", "")).substr(0, 12), "pan_servo": str(G7.get("pan_servo", ""))}
