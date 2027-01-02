extends SceneTree
## Baustelle (Nr. haeuser-3, Punkt 6): prüft bau_einbau.gd im echten Simulator, ohne Bild:
##   cd simulator3d && HOME=<leer> <godot> --headless --path . -s "$PWD/../werkzeuge/bau_einbau_test.gd" -- --no-update --no-inhalte
## Baut mit MW_BAUSTELLE=alt (alles wie früher) und ruft dann die Einbaustellen selbst auf: so steht vorher und nachher nebeneinander. Gilt mit
## und ohne die fünf Stellen in scenes.gd. Drei Lagen: allein, als Ort der Welt «Zuhause» und als Nachbar des Gartens. Geprüft:
## Hindernisse, Wärmebild, Zufall unberührt · Türsensor, Scheibe, Werkzeugkiste · nichts Altes mehr zu sehen · Grössen gleich · Testlauf,
## Prüfstand, --quality, MW_BAUSTELLE=alt · Stufen nach Abstand · leichte Fassung · Schnee · laufender Faden · Aufräumen.

const Einbau = preload("res://scripts/bau_einbau.gd")
const Ding = preload("res://scripts/bau_material.gd")
const Quality = preload("res://scripts/quality.gd")
const Sperre = preload("res://scripts/faden_sperre.gd")
var main
var fehler := 0


func ok(was: String, gut: bool) -> void:
	print("  ok   " if gut else "  FEHLER ", was)
	if not gut:
		fehler += 1


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _bilder(n: int) -> void:
	for i in range(n):
		await process_frame


func _waerme(n: Node) -> Array:
	"""alles auf Ebene 2 unter n: Netz, Lage, Material, sichtbar"""
	var out := []
	for c in n.find_children("*", "MeshInstance3D", true, false):
		if c.layers == 2:
			out.append([c.mesh, c.global_transform, c.material_override, c.is_visible_in_tree()])
	return out


func _hindernisse() -> Array:
	return main.obstacles.map(func(x: Dictionary) -> String: return "%s %s %s %s %s" % [x.get("c"), x.get("h"), x.get("r"), x.get("ht"), x.get("po")])


func _abdruck(n: Node) -> Dictionary:
	return {"Wärmebild": _waerme(n), "Hindernisse": _hindernisse(), "Zufall der Szene": main.scenes.rng.state,
			"Ziele": var_to_str(main.obj), "Gegenstände": main.test_props.keys(), "Türe": main.door_node, "Scheibe": main.window_mat, "Türlicht": main.door_light}


func _vergleich(wo: String, a: Dictionary, b: Dictionary) -> void:
	for k: String in a:
		ok("%s: %s gleich%s" % [wo, k, " (%d)" % a[k].size() if a[k] is Array else ""], a[k] == b[k])


func _finde(w: Node, p: Vector3) -> Node3D:
	for k in w.get_children():
		if k is Node3D and not k is VisualInstance3D and k.position.is_equal_approx(p):
			return k
	return null


func _run() -> void:
	main.eco_idle = false
	main._check_active()
	main.auto_perf = false
	main.control({"action": "set", "id": "auto", "value": false})
	main._set_quality("nice")
	await _bilder(10)
	for lage in ["allein", "ort", "nachbar"]:
		await _lage(lage)
	await _ueberall()
	await _echt()
	_formen()
	main.set_scene("camping")
	await _bilder(20)
	ok("Szenenwechsel räumt auf", main.scene_parent.find_children("baustelle_neu", "", true, false).is_empty())
	OS.set_environment("MW_BAUSTELLE", "")
	print("FERTIG: %d Fehler" % fehler)
	quit(1 if fehler > 0 else 0)


func _lage(lage: String) -> void:
	OS.set_environment("MW_BAUSTELLE", "alt")
	main.welt_solo = lage == "allein"
	main.set_scene("garten" if lage == "nachbar" else "baustelle")
	await _bilder(20)
	var sc = main.scenes
	var w: Node3D = sc.root
	if lage == "nachbar":
		w = sc.root.get_node("nachbar_baustelle")
	var c := _finde(w, Vector3(-14, 0, -10))
	var ex := _finde(w, Vector3(6, 0, -16))
	var tools := _finde(w, Vector3(-6, 0, -8))
	ok("%s: die alte Baustelle steht, nichts Neues da" % lage, c != null and ex != null and tools != null and w.get_node_or_null("baustelle_neu") == null)
	# dazu je ein Versteck jeder Art an festen Orten, mehr Paletten: so kommen alle Sorten vor
	var verst := []
	var i := 0
	var root0: Node3D = sc.root
	sc.root = w
	for kind: String in ["container", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "pallets", "crates", "crates", "crates", "crates", "barrels", "wall", "bush"]:
		var p := Vector3(-18.0 + 3.7 * (i % 10), 0, 6.0 + 7.0 * (i / 10))
		var n0: int = w.get_child_count()
		sc.prop(kind, p, 0.3 * i)
		p.y = main.ground_y(p.x, p.z)
		verst.append([kind, p, 0.3 * i, w.get_children().slice(n0)])
		i += 1
	await _bilder(3)
	var vor := _abdruck(w)
	var gross := _kasten(w)
	var hell := _sichtbar(w)
	OS.set_environment("MW_BAUSTELLE", "")
	seed(3)
	var z := randi()
	seed(3)
	var t0 := Time.get_ticks_msec()
	Einbau.platz(sc, c, ex, tools, w.get_children())
	for e: Array in verst:
		Einbau.versteck(sc, e[0], e[1], e[2], e[3])
	print("       %s: gebaut in %d ms, %d Netze bisher" % [lage, Time.get_ticks_msec() - t0, Einbau.gebaut])
	ok("%s: gemeinsamer Zufall unberührt" % lage, randi() == z)
	sc.root = root0
	_vergleich(lage, vor, _abdruck(w))
	var v = w.get_node("baustelle_neu")
	var anz: int = v.teile.size()
	ok("%s: %d neue Teile, alle Arten (%s)" % [lage, anz, ", ".join(_arten(v))], anz == 13 + verst.size() - 1 and _arten(v).size() >= 18)
	var n1: Array = v.teile.filter(func(e: Dictionary) -> bool: return not e["node"].visible or e["alte"].any(func(k: Node3D) -> bool: return k.visible))
	ok("%s: keine alte Kiste zu sehen" % lage, n1.is_empty())
	var rest := _sichtbar(w).filter(func(k: Node) -> bool: return k in hell and _gehoert(k, [c, ex, tools]) and k != v.teile.filter(func(e: Dictionary) -> bool: return e["art"] == "buero")[0]["scheibe"])
	ok("%s: in Büro, Bagger und Kiste bleibt nur die leuchtende Scheibe %s" % [lage, rest], rest.is_empty())
	var uebrig := _sichtbar(w).filter(func(k: Node) -> bool: return k in hell and k.get_parent() == w and (k.mesh is BoxMesh and ((k.mesh as BoxMesh).size.y > 10.0 or (k.mesh as BoxMesh).size.x > 20.0 and (k.mesh as BoxMesh).size.y > 0.05)))
	ok("%s: Kran und Zaun von früher sind weg %s" % [lage, uebrig], uebrig.is_empty())
	for e: Dictionary in v.teile:                                      # so gross wie vorher
		if (e["alte"] as Array).is_empty() or not gross.has(e["alte"][0]):
			continue
		var a := AABB()
		for k: Node3D in e["alte"]:
			a = gross[k] if a.size == Vector3.ZERO else a.merge(gross[k])
		var b: AABB = _netzkasten(e)
		if e["art"] in ["rohre", "bauzaun"]:                            # die alten Rohre liegen ineinander, der Zaun hängt am ersten Teil
			ok("%s: %s gleich hoch (%.2f / %.2f m)" % [lage, e["art"], a.size.y, b.size.y], absf(a.size.y - b.size.y) < 0.03)
			continue
		var d := b.size - a.size
		var tief: bool = e["art"] in ["schalbretter", "eisen", "kies"]       # flache Ware: nie höher, aber niedriger als der alte Stapel
		ok("%s: %s so gross wie vorher (%.2f %.2f %.2f, anders um %.2f %.2f %.2f)" % [lage, e["art"], a.size.x, a.size.y, a.size.z, d.x, d.y, d.z],
				maxf(d.x, d.z) < (1.9 if e["art"] == "kran" else 0.35) and d.y < 0.16 and (tief or d.y > -0.35))
	Einbau.platz(sc, c, ex, tools, w.get_children())
	ok("%s: zweiter Aufruf tut nichts" % lage, v.teile.size() == anz)
	_tuer(lage, v, c, tools)
	_schalter(lage, v)
	if lage == "allein":
		_stufen(v)
		_schnee(v)
		_faden(v)
	else:
		v.stand()
	await _bilder(3)
	ok("%s: danach ist das Wärmebild noch gleich" % lage, _waerme(w) == vor["Wärmebild"])


func _arten(v) -> Array:
	var a := {}
	for e: Dictionary in v.teile:
		a[e["art"]] = true
	return a.keys()


func _gehoert(k: Node, wem: Array) -> bool:
	return wem.any(func(x: Node) -> bool: return x.is_ancestor_of(k))


func _sichtbar(n: Node) -> Array:
	return n.find_children("*", "MeshInstance3D", true, false).filter(func(c): return c.layers == 1 and c.is_visible_in_tree() and c.mesh != null)


func _kasten(w: Node) -> Dictionary:
	var out := {}
	for k in _sichtbar(w):
		var rel := Transform3D()
		if k.get_parent() == w:                                         # Mauer: in ihrer eigenen Drehung messen
			rel = Transform3D(Basis(), k.position) if absf(k.rotation.y) > 0.0001 else k.transform
		else:
			rel = k.transform
		out[k] = rel * (k.mesh as Mesh).get_aabb()
	return out


func _netzkasten(e: Dictionary) -> AABB:
	var b := AABB()
	for k: String in ["haus", "auto"]:
		var n: Mesh = e["netze"][0][0 if k == "haus" else 1]
		if n != null:
			b = n.get_aabb() if b.size == Vector3.ZERO else b.merge(n.get_aabb())
	return b


func _tuer(lage: String, v, c: Node3D, tools: Node3D) -> void:
	var t: Dictionary = v.teile.filter(func(e: Dictionary) -> bool: return e["art"] == "tuer")[0]
	var tuer: Node3D = t["node"].get_parent()
	if lage != "nachbar":
		ok("%s: das Blatt hängt an der Tür des Sensors" % lage, tuer == main.door_node)
	var mitte: Vector3 = t["auto"].mesh.get_aabb().get_center()
	var zu: Vector3 = c.global_transform.affine_inverse() * (t["node"].global_transform * mitte)
	tuer.rotation.y = -1.3
	var auf: Vector3 = c.global_transform.affine_inverse() * (t["node"].global_transform * mitte)
	tuer.rotation.y = 0.0
	ok("%s: die Tür öffnet nach aussen (%.2f m)" % [lage, auf.z - zu.z], auf.z - zu.z > 0.3)
	var s: MeshInstance3D = v.teile.filter(func(e: Dictionary) -> bool: return e["art"] == "buero")[0]["scheibe"]
	ok("%s: die leuchtende Scheibe ist die alte" % lage, s != null and s.visible and (lage == "nachbar" or s.material_override == main.window_mat))
	var k: Dictionary = v.teile.filter(func(e: Dictionary) -> bool: return e["art"] == "kiste")[0]
	tools.visible = false
	ok("%s: verschwindet die Werkzeugkiste, ist auch das neue Bild weg" % lage, not k["haus"].is_visible_in_tree() and not k["auto"].is_visible_in_tree())
	tools.visible = true
	if lage != "nachbar":
		ok("%s: Werkzeugkiste weiter in test_props" % lage, main.test_props.get("Werkzeugkiste") == tools)


func _schalter(lage: String, v) -> void:
	var s: MeshInstance3D = v.teile.filter(func(e: Dictionary) -> bool: return e["art"] == "buero")[0]["scheibe"]
	var altes := func() -> bool:
		v.stand()
		return v.teile.all(func(e: Dictionary) -> bool: return not e["node"].visible and e["alte"].all(func(k: Node3D) -> bool: return k.visible)) and is_equal_approx(s.position.z, 1.22)
	var neues := func() -> bool:
		v.stand()
		return v.teile.all(func(e: Dictionary) -> bool: return e["node"].visible and not e["alte"].any(func(k: Node3D) -> bool: return k.visible)) and s.position.z < 1.2
	main.testrun.running = true
	ok("%s: Testlauf alt" % lage, altes.call())
	main.testrun.running = false
	ok("%s: nach dem Testlauf neu" % lage, neues.call())
	main.pruef.running = true
	ok("%s: Prüfstand alt" % lage, altes.call())
	main.pruef.running = false
	ok("%s: nach dem Prüfstand neu" % lage, neues.call())
	OS.set_environment("MW_BAUSTELLE", "alt")
	ok("%s: MW_BAUSTELLE=alt zeigt das Alte, nichts Neues entsteht" % lage, altes.call() and not Einbau.an(main))
	OS.set_environment("MW_BAUSTELLE", "")
	ok("%s: danach neu" % lage, neues.call() and Einbau.an(main))
	var fl = load("res://scripts/flora.gd")
	fl.modus = "alt"
	ok("%s: --quality schaltet aus" % lage, not Einbau.an(main))
	fl.modus = ""


func _stufen(v) -> void:
	var e: Dictionary = v.teile.filter(func(x: Dictionary) -> bool: return x["art"] == "bagger")[0]
	var auge: Vector3 = (e["node"] as Node3D).global_position
	ok("Abstand zählt bis zum Rand des Teils", v.abstand(e, [auge + Vector3(0, 0.5, 0)]) < 0.01 and absf(v.abstand(e, [auge + Vector3(0, 30.0, 0)]) - 26.2) < 0.3)
	var ort: Node3D = e["node"].get_parent()
	var p0 := ort.position
	var folge := []
	for d: float in [500.0, 30.0, 8.0]:
		ort.position = main.view_cam.global_position + Vector3(d, -1.0, 0)
		v.stand()
		folge.append(e["stufe"])
	ort.position = p0
	ok("Stufen nach Abstand %s (erwartet fern 0, 30 m höchstens 1, 8 m 2)" % [folge], folge[0] <= 1 and folge[2] == 2)
	var anz: int = Einbau.gebaut
	v.stand()
	ok("im Spiel wird nichts gebaut", Einbau.gebaut == anz)
	Quality.set_lite(true)
	v.stand()
	ok("leichte Fassung: alles Stufe 0", v.teile.all(func(x: Dictionary) -> bool: return int(x["stufe"]) == 0))
	Quality.set_lite(false)
	v.stand()


func _schnee(v) -> void:
	var d = load("res://scripts/schnee_dinge.gd").new()
	d.main = main
	var davor = main.schnee.dinge
	main.schnee.dinge = d
	d.stellen(1.0, Vector3(0, 2, -14))
	v.stand()
	var b: Array = v.teile.filter(func(e: Dictionary) -> bool: return e["art"] == "bagger")
	ok("Schnee liegt auf dem Bagger, nicht auf Scheiben und Netzen", b[0]["schnee"].visible and b[0]["schnee"].mesh != null and (b[0]["schnee"].layers & (1 | 2)) == 0
			and v.teile.all(func(e: Dictionary) -> bool: return e["klar"].material_overlay == null and e["haus"].material_overlay == null and e["auto"].material_overlay == null))
	d.weg()
	v.stand()
	ok("Schnee weg", v.teile.all(func(e: Dictionary) -> bool: return not e["schnee"].visible and e["schnee"].layers == main.HELPER_LAYER))
	main.schnee.dinge = davor
	d.queue_free()


func _faden(_v) -> void:
	"""rechnet gerade ein anderer (Häuser, Fahrzeuge), wartet der Hauptfaden, bevor er selbst baut"""
	Sperre.warten(Sperre._nr)
	var nr := Sperre.los("haus", func() -> void: OS.delay_msec(150))
	var t0 := Time.get_ticks_msec()
	Einbau.netze_fuer("container", {"col": Color(0.123, 0.4, 0.5)}, 1)
	ok("wartet auf einen laufenden Faden (%d ms)" % (Time.get_ticks_msec() - t0), nr >= 0 and Time.get_ticks_msec() - t0 >= 100)


func _ueberall() -> void:
	"""ausserhalb der Baustelle: nur Container und Paletten sind neu"""
	main.welt_solo = true
	OS.set_environment("MW_BAUSTELLE", "alt")
	main.set_scene("camping")
	await _bilder(20)
	var sc = main.scenes
	var w: Node3D = sc.root
	var i := 0
	for kind: String in ["container", "pallets", "pallets", "pallets", "crates", "barrels", "wall"]:
		var n0: int = w.get_child_count()
		var p := Vector3(20.0 + 8.0 * i, 0, 30)
		sc.prop(kind, p, 0.2)
		var neue: Array = w.get_children().slice(n0)
		OS.set_environment("MW_BAUSTELLE", "")
		Einbau.versteck(sc, kind, Vector3(p.x, main.ground_y(p.x, p.z), p.z), 0.2, neue)
		OS.set_environment("MW_BAUSTELLE", "alt")
		i += 1
	OS.set_environment("MW_BAUSTELLE", "")
	var arten: Array = w.get_node("baustelle_neu").teile.map(func(e: Dictionary) -> String: return e["art"])
	ok("anderswo nur Container und Paletten neu: %s" % [arten], arten == ["container", "paletten", "paletten", "paletten"])


class Eingebaut extends "res://scripts/scenes.gd":
	"""scenes.gd mit den fünf Stellen, auch solange sie dort noch fehlen (doppelt sind sie unschädlich: platz tut beim zweiten Mal nichts)"""
	const E := preload("res://scripts/bau_einbau.gd")
	func prop(kind: String, p: Vector3, rot_y: float) -> void:
		var n0 := root.get_child_count()
		super(kind, p, rot_y)
		p.y = m.ground_y(p.x, p.z)
		if E.an(m) and root.get_child_count() > n0 and not root.get_children().slice(n0).any(func(x: Node) -> bool: return not x.find_children("bau_neu", "", true, false).is_empty()):
			E.versteck(self, kind, p, rot_y, root.get_children().slice(n0))

	func _baustelle() -> void:
		var n0 := root.get_child_count()
		super()
		var neue := root.get_children().slice(n0)
		var wer := []
		for o: Vector3 in [Vector3(-14, 0, -10), Vector3(6, 0, -16), Vector3(-6, 0, -8)]:
			for k in neue:
				if k is Node3D and not k is VisualInstance3D and k.position.is_equal_approx(o):
					wer.append(k)
		if E.an(m):
			E.platz(self, wer[0], wer[1], wer[2], neue)


func _echt() -> void:
	"""die ganze Szene samt gewürfelten Verstecken, alt und neu gebaut: gleicher Zufall, gleiche Hindernisse, gleiches Wärmebild"""
	var s := Eingebaut.new()
	s.m = main
	var davor = main.scenes
	main.scenes = s
	for wo: Array in [["baustelle", false], ["garten", false], ["parkplatz", true], ["verstecken", true]]:
		var d := []
		for alte: bool in [true, false]:
			OS.set_environment("MW_BAUSTELLE", "alt" if alte else "")
			main.welt_solo = wo[1]
			var t0 := Time.get_ticks_msec()
			main.set_scene(wo[0])
			t0 = Time.get_ticks_msec() - t0
			var ecken := []
			for c in s.root.find_children("*", "MeshInstance3D", true, false):
				if c.layers == 2 and c.mesh != null and c.is_visible_in_tree():
					# die gemeinsamen Wärme-Stoffe beim Namen (ihre Temperatur ändert sich mit der Uhr); manches Material entsteht je Szene neu
					var stoff = main.tmats.find_key(c.material_override)
					if stoff == null:
						stoff = main.tmat_fixed_cache.find_key(c.material_override)
					ecken.append("%s %s %s" % [c.global_transform, c.mesh.get_aabb(), stoff if stoff != null else "eigenes"])
			d.append({"Wärmebild": ecken, "Hindernisse": _hindernisse(), "Zufall der Szene": s.rng.state, "Ziele": var_to_str(main.obj)})
			var vs: Array = s.root.find_children("baustelle_neu", "", true, false)
			var n := 0
			for v in vs:
				n += v.teile.size()
			print("       %s %s: Szene gebaut in %d ms, %d neue Teile" % [wo[0], "alt" if alte else "neu", t0, n])
			ok("%s %s: neue Teile %d" % [wo[0], "alt" if alte else "neu", n], (n == 0) == alte)
			await _bilder(5)
		_vergleich("ganze Szene " + str(wo[0]), d[0], d[1])
	main.scenes = davor


func _formen() -> void:
	var da := {}
	for k in range(200):
		da[Ding.PALETTEN_PLATZ[int(Einbau.zahl(Vector3(k * 1.37, 0, k * 0.61)) * 5.999)]] = true
	ok("am Palettenplatz kommen alle Sorten vor", da.size() == Ding.PALETTEN_PLATZ.size())
