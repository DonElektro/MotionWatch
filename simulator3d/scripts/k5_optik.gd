extends "res://scripts/schlucht_optik.gd"
## Kapitel 5 «Das Versprechen»: grauer, trockener Gratfels mit Flechten, Geröll in den Mulden, karger Alpenrasen am Gipfel, die Kammer
## aus dem gleichen Fels. Nacht, Sturm und Stirnlampe bleiben (kit_k5.gd setzt sie nach uns); neu ist nur das Morgenlicht ab dem
## Sonnenaufgang. Die Tritte haben eine helle Kante, damit man sie auch mit der Stirnlampe sieht.


func werte() -> Dictionary:
	return {"ton": Vector3(0.56, 0.545, 0.515), "warm": Vector3(1.16, 1.02, 0.86), "moos": 0.22, "hell": 1.1, "nass": 0.0, "erde": 0.42, "teil": 0.74, "kies": Vector3(0.27, 0.255, 0.225), "versatz": 0.0, "gras": 2.2,
			"blumen": 0.1, "farn": 0, "stein": Color(0.42, 0.4, 0.37),
			"licht": {"sonne": 1.7, "umgebung": 1.05, "belichtung": 1.0, "dunst": 0.0012, "sonne_farbe": Color(1.0, 0.86, 0.66),
				"umgebung_farbe": Color(0.68, 0.74, 0.84), "dunst_farbe": Color(0.86, 0.82, 0.78)}}


func _licht_an() -> bool:
	return kit.k3 == null or not (bool(kit.k3.nacht) or bool(kit.k3.sturm))


func rasen_bei(s: float, q: float, _rel: float) -> float:
	var t: Vector2 = sch.tal(s, q)
	var n := _nz.get_noise_2d(t.x * 1.2, t.y * 1.2)
	var w := _breite(s)
	var grat_ := 0.12 + 0.5 * smoothstep(0.1, 0.4, n)                 # the crest: rock and scree, a tuft here and there
	var wiese := 0.6 + 0.7 * n
	var k := smoothstep(116.0, 124.0, s)                                # the summit
	var fern := smoothstep(w + 3.0, w + 6.0, absf(q))
	return clampf(lerpf(grat_, wiese, maxf(k, fern)), 0.0, 1.0)


func _weide(_s: float, _q: float, _rel: float) -> float:
	return 0.75


func kahl(s: float, q: float) -> bool:
	return absf(s - 150.0) < 5.0 and q < -16.5                       # the chamber and its passage


func _eigenes() -> void:
	# the floor of the chamber and of the passage: the same rock, exactly as flat as before
	var boden_alt: Material = m.mat(Color(0.46, 0.44, 0.41))
	var n: Node = par.holder.get_node_or_null("kit_kammer")
	if n == null:
		return
	for x in n.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = x
		if mi.material_override == boden_alt and mi.mesh is BoxMesh:
			_setzen(mi, "mesh", StilFels.faerben(mi.mesh, Color(0.85, 0.1, 0.1)))
			_setzen(mi, "material_override", fels_mt)
