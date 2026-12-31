extends SceneTree
## Test der biegsamen Kabel am Kamerakopf (Gehäuse v7, gehaeuse-5; simulator3d/scripts/gehaeuse_kabel.gd, Tabellen kabel_v7.json), ohne Bild:
## Enden bleiben am Haken und an der Klemme, Schlaufe bleibt gleich lang, nichts springt, rot nur wenn sie zu kurz ist, Dauer.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/werkstatt_kabel_test.gd"
## Ende: «Kabel-Test OK» oder «SCRIPT ERROR: Kabel-Test: …» (Exit-Code 0 / 1).

const HAKEN := Vector3(0, -0.046, 0.044)
const KLEMME := Vector3(-0.009, -0.0453, 0.096)
var errs := []


func yes(what: String, c: bool) -> void:
	if not c:
		errs.append(what)


func _init() -> void:
	var KABEL = load("res://scripts/gehaeuse_kabel.gd")
	var D: Dictionary = KABEL.daten()
	yes("kabel_v7.json gelesen", not D.is_empty())
	if D.is_empty():
		ende()
		return
	var a := Node3D.new()
	var b := Node3D.new()
	root.add_child(a)
	root.add_child(b)
	var k = KABEL.new()
	yes("bau", k.bau(a, b))
	var groesste := 0.0
	for regen in [false, true]:
		var alt := PackedVector3Array()
		for g in range(-140, 141, 1):
			var l: Array = KABEL.linie("kurz" if regen else "lang", -float(g))
			var P: PackedVector3Array = l[0]
			var h := Basis(Vector3.UP, deg_to_rad(-g)) * HAKEN
			yes("Haken bei %d (Regenhaube %s)" % [g, regen], P[0].distance_to(h) < 0.0005)
			yes("Klemme bei %d" % g, P[P.size() - 1].distance_to(KLEMME) < 0.0003)
			var le := 0.0
			for i in P.size() - 1:
				le += P[i].distance_to(P[i + 1])
			if not regen:
				yes("Länge bei %d: %.1f mm" % [g, le * 1000.0], le > 0.216 and le < 0.232)
			if not alt.is_empty():
				for i in P.size():
					yes("Sprung bei %d" % g, P[i].distance_to(alt[i]) < 0.003)
			alt = P
			k.stelle(g, g / 2.0, regen)
			groesste = maxf(groesste, k.ms_last)
			yes("rot bei %d (Regenhaube %s)" % [g, regen], k.zu_kurz == (regen and absi(g) > 108))
			yes("Farbe bei %d" % g, (k.schlaufe.material_override.vertex_color_use_as_albedo) == not k.zu_kurz)
	for t in range(-70, 71, 5):
		var P: PackedVector3Array = KABEL.linie("kopf", float(t))[0]
		yes("Kopf-Kabel am Haken bei %d" % t, P[P.size() - 1].distance_to(HAKEN) < 0.0003)
		var aus := Basis(Vector3.RIGHT, deg_to_rad(t)) * (Vector3(-0.017, -0.0183, 0.0055) - Vector3(0, 0.005, 0)) + Vector3(0, 0.005, 0)
		yes("Kopf-Kabel am Schlitz bei %d" % t, P[0].distance_to(aus) < 0.0004)
	k.stelle(0, 0, false, true)
	yes("Transporthaube: eigene Lage", k.variante == "haube")
	k.stelle(30, 0, false, true)
	yes("Transporthaube, gedreht: normale Lage", k.variante == "lang")
	for mi in [k.schlaufe, k.kopf]:
		var A: Array = mi.mesh.surface_get_arrays(0)
		yes("Netz ohne NaN", (A[Mesh.ARRAY_VERTEX] as PackedVector3Array)[7].is_finite())
		yes("Grösse", mi.mesh.get_aabb().size.length() < 0.35)
	k.zeige(false)
	yes("ausblenden", not k.schlaufe.visible and not k.kopf.visible)
	k.weg()
	print("längstes Zeichnen: %.1f ms" % groesste)
	ende()


func ende() -> void:
	if errs.is_empty():
		print("Kabel-Test OK")
	else:
		for e in errs.slice(0, 12):
			printerr("SCRIPT ERROR: Kabel-Test: " + e)
		print("%d Fehler" % errs.size())
	quit(0 if errs.is_empty() else 1)
