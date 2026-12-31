extends SceneTree
## Test: tiefer Schnee (schnee.gd).
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/schnee_test.gd" -- --no-update --no-tour
## Zweiter Start mit «--quality medium» dahinter: alles aus.
## Mit Bild (unter Xvfb): xvfb-run -a <godot> --path . --rendering-driver opengl3 -s "$PWD/../werkzeuge/schnee_test.gd" -- --no-update
##   --no-tour --kamera: die Bilder aller Kameras von MoveEye mit und ohne tiefen Schnee, höchstens 0,5 von 255 Unterschied.
## Ende: «Schnee-Test OK» oder «SCRIPT ERROR: Schnee-Test: …» (Exit-Code 0 / 1).

var errs: Array = []
var main
var s


func ok(was: String, cond: bool) -> void:
	print("  ok  " if cond else "  FEHLER  ", was)
	if not cond:
		errs.append(was)


func _initialize() -> void:
	OS.set_environment("MW_SCHNEE", "")
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _ende() -> void:
	OS.set_environment("MW_SCHNEE", "")
	Engine.time_scale = 1.0
	paused = false
	for e in errs:
		print("SCRIPT ERROR: Schnee-Test: ", e)
	if errs.is_empty():
		print("Schnee-Test OK")
	quit(0 if errs.is_empty() else 1)


func _warten(sek: float) -> void:
	RenderingServer.render_loop_enabled = false        # beim Warten nichts zeichnen
	await create_timer(sek, true, false, true).timeout
	RenderingServer.render_loop_enabled = true


func _winter() -> void:
	main.jahreszeiten.set_mode("winter")
	main.jahreszeiten.snow_mode = "on"
	main.bt_season = "winter"
	main.ambient = -4.0
	main.gusts = false


func _tick(an: bool) -> void:
	OS.set_environment("MW_SCHNEE", "" if an else "alt")
	s._lage()


func _ganz_aus(was: String) -> void:
	s._lage()
	var sichtbar := false
	for n in [s._aussen, s._innen, s._fl]:
		sichtbar = sichtbar or (n != null and n.visible)
	var p = main.explore.person if main.explore != null else null
	ok("%s: alles aus" % was, not s.an() and not s._an and not sichtbar and s.tiefe(-15.5, -21.0) == 0.0 and s.tempo(p) == 1.0)
	ok("%s: alte Flocken unberührt" % was, main.snow.material_override == null)


func _run() -> void:
	main.eco_idle = false
	main._check_active()
	for i in range(10):
		await process_frame
	s = main.schnee
	ok("schnee.gd eingebaut", s != null)
	_winter()
	var args := OS.get_cmdline_user_args()
	if "--quality" in args or "--quality" in OS.get_cmdline_args():
		main.weather = "snow"
		main.wetter.snow_cm = 40.0
		await _warten(1.0)
		_ganz_aus("--quality")
		ok("--quality: nichts angelegt", s._aussen == null and s._fl == null)
		_ende()
		return
	if "--kamera" in args:
		await _kamera()
		_ende()
		return
	for szene in ["camping", "garten", "ferienpark", "bergtal"]:
		await _szene(szene)
	await _anderer_platz()
	await _stufe2()
	# Testlauf und Prüfstand
	main.weather = "snow"
	main.wetter.snow_cm = 40.0
	s._lage()
	for i in range(20):                           # die Flocken entstehen in Stücken
		s._process(0.02)
	ok("vorher an, Flocken da", s._an and s._fl != null and s._fl.visible and main.snow.material_override == s._alt_mat)
	main.set_process(false)                       # sonst arbeitet der Testlauf wirklich
	for o in [["Testlauf", main.testrun], ["Prüfstand", main.pruef]]:
		o[1].set_process(false)
		o[1].running = true
		_ganz_aus(o[0])
		o[1].running = false
		s._lage()
		s._process(0.02)
		ok("nach %s wieder an" % o[0], s._an)
	_ende()


func _szene(szene: String) -> void:
	main.weather = "clear"
	main.wetter.snow_cm = 60.0                    # höchster Wert des Reglers
	main.set_scene(szene)
	for i in range(300):
		await _warten(0.1)
		if s._da and i > 20:
			break
	ok("%s: Karte steht (%s)" % [szene, s.info()], s._an and s._da)
	# ground_y, Hindernisse gleich
	var orte: Array = []
	for i in range(600):
		orte.append(Vector2(-55.0 + fmod(i * 7.37, 110.0), -55.0 + fmod(i * 3.91, 110.0)))
	var h_an := orte.map(func(q): return main.ground_y(q.x, q.y))
	var ob_an: int = main.obstacles.size()
	var t_an: float = main.ambient
	_tick(false)
	ok("%s: MW_SCHNEE=alt aus" % szene, not s._an and s.tiefe(-15.5, -21.0) == 0.0)
	var h_aus := orte.map(func(q): return main.ground_y(q.x, q.y))
	ok("%s: ground_y gleich" % szene, h_an == h_aus)
	ok("%s: Hindernisse und Temperatur gleich" % szene, ob_an == main.obstacles.size() and t_an == main.ambient)
	_tick(true)
	# Ebenen
	for n in [s._aussen.get_child(0), s._aussen.get_child(15), s._innen.get_child(0)]:
		ok("%s: %s nur im Fenster" % [szene, n.name], n.layers == 1152 and n.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
		for v in main.vps:
			for c in (v as Node).find_children("*", "Camera3D", true, false):
				ok("%s: %s sieht %s nicht" % [szene, c.name, n.name], (int(c.cull_mask) & int(n.layers)) == 0)
	# Obergrenze, Verwehung
	var hoechst := 0.0
	for q in orte:
		hoechst = maxf(hoechst, s.tiefe(q.x, q.y))
	var karte := 0.0
	for i in range(0, s._k.size(), 4):
		karte = maxf(karte, clampf(s.offen * s._k[i + 1] + s.verweh * s._k[i + 2], 0.0, s.HOECHST))
	ok("%s: höchstens 45 cm (%.3f, Karte %.3f)" % [szene, hoechst, karte], hoechst <= 0.4501 and karte <= 0.4501)
	ok("%s: offen höchstens 12 cm (%.3f)" % [szene, s.offen], s.offen <= 0.1201)
	ok("%s: Verwehungen da" % szene, karte > 0.3)
	# Wege
	var n_weg := 0
	var weg := 0.0
	for k in s._wege:
		for e in s._wege[k]:
			for u in [0.0, 0.33, 0.7]:
				var q: Vector2 = (e[0] as Vector2).lerp(e[1], u)
				if q.length() < 60.0:
					n_weg += 1
					weg = maxf(weg, s.tiefe(q.x, q.y))
	if s._strasse < 1.0e6:
		for x in range(-40, 41, 2):
			n_weg += 1
			weg = maxf(weg, s.tiefe(x, s._strasse))
	print("      Wege: ", n_weg, " Punkte, tiefster ", snappedf(weg, 0.001))
	ok("%s: auf Wegen höchstens 3 cm" % szene, weg <= 0.0301)
	if szene == "camping":
		ok("camping: Wege gefunden", n_weg > 50)
		var a: float = s.tiefe(-15.9, -20.2)
		ok("camping: an der Hecke tief (%.2f)" % a, a > 0.25)
		ok("camping: MoveEye frei", s.tiefe(0.5, 0.5) == 0.0)
	# Häuser
	var n_haus := 0
	for o in main.obstacles:
		if s._haus(o) and (o["c"] as Vector2).length() < 40.0 and n_haus < 12:
			n_haus += 1
			var innen := 0.0
			for d in [Vector2.ZERO, Vector2(0.5, 0.3), Vector2(-0.6, -0.5)]:
				var w3: Vector3 = o["b"] * Vector3(d.x * o["h"].x, 0.0, d.y * o["h"].y)
				innen = maxf(innen, s.tiefe(o["c"].x + w3.x, o["c"].y + w3.z))
			ok("%s: im Haus %d kein Schnee" % [szene, n_haus], innen == 0.0)
	if szene == "bergtal":
		for d in main.scenes.data["bergtal"].decks:
			var w: Vector3 = s._bt.W(Vector3(d[0].x, 0.0, d[0].y))
			if Vector2(w.x, w.z).length() < 45.0:
				n_haus += 1
				ok("bergtal: Hüttenboden ohne Schnee", s.tiefe(w.x, w.z) == 0.0)
	if szene == "ferienpark":
		ok("ferienpark: begehbare Häuser gefunden (%d)" % s._innenraeume.size(), s._innenraeume.size() >= 2 and s._tueren.size() == s._innenraeume.size())
		for i in range(s._innenraeume.size()):
			var rm: Array = s._innenraeume[i]
			var tu: Array = s._tueren[i]
			s._hohl = [rm]                                       # (sonst nur im Umkreis von 60 m)
			var drin: float = s.tiefe(rm[0].x, rm[0].y)
			var vorn := 0.0
			for m in [0.3, 0.8, 1.4]:
				var q: Vector2 = tu[0] + (tu[1] as Vector2) * float(m)
				vorn = maxf(vorn, s.tiefe(q.x, q.y))
			ok("ferienpark: Haus %d innen 0, vor der Tür geräumt (%.3f)" % [i, vorn], drin == 0.0 and vorn <= 0.0301)
		s._hohl_nah()
	if szene != "camping":
		ok("%s: Haus gefunden" % szene, n_haus > 0)


# ---- mit Bild ---------------------------------------------------------------------------------------------------------------
func _bilder() -> Array:
	"""je Kamera das hellste von vier Bildern (Zeichenfehler der Software-Grafik)"""
	var out: Array = []
	for v in main.vps:
		var sv: SubViewport = v
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		for i in range(3):
			await RenderingServer.frame_post_draw
		var best: Image = null
		var hell := -1.0
		for i in range(4):
			await RenderingServer.frame_post_draw
			var b: Image = sv.get_texture().get_image()
			b.convert(Image.FORMAT_RGB8)
			var h := 0.0
			var d := b.get_data()
			for k in range(0, d.size(), 97):
				h += d[k]
			if h > hell:
				hell = h
				best = b
		sv.render_target_update_mode = SubViewport.UPDATE_DISABLED
		out.append(best)
	return out


static func _abstand(a: Image, b: Image) -> Vector2:
	"""[Mittel, grösster Unterschied] von 255"""
	var x := a.get_data()
	var y := b.get_data()
	var sum := 0.0
	var mx := 0
	for i in range(x.size()):
		var d := absi(x[i] - y[i])
		sum += d
		mx = maxi(mx, d)
	return Vector2(sum / maxf(1.0, x.size()), mx)


func _kamera() -> void:
	main.auto_perf = false
	main.control({"action": "set", "id": "auto", "value": false})
	DisplayServer.window_set_size(Vector2i(320, 180))
	for v in main.vps:
		(v as SubViewport).render_target_update_mode = SubViewport.UPDATE_DISABLED
	main.set_scene("camping")
	main.set_hour(13.0)
	for w in (["snow"] if "--nur-schnee" in OS.get_cmdline_user_args() else ["snow", "clear"]):
		main.weather = w
		main.wind = 20.0
		main.wetter.snow_cm = 25.0
		main._update_sky()
		paused = false
		Engine.time_scale = 1.0
		await _warten(14.0 if w == "snow" else 13.0)                # die alten Flocken fliegen (bzw. sind gelandet)
		for v in main.visitors.get_children():
			v.queue_free()
		await _warten(0.3)
		for l in root.find_children("*", "SpotLight3D", true, false):   # Fehler der Software-Grafik (haeuser-1)
			if (l as SpotLight3D).light_energy <= 0.0:
				(l as SpotLight3D).visible = false
		root.disable_3d = true
		paused = true                                               # nichts bewegt sich mehr, auch TIME steht
		Engine.time_scale = 0.0
		_tick(false)
		var alt := await _bilder()
		_tick(true)
		s._process(0.0)
		ok("%s: neu ist an" % w, s._an and s._da and s._aussen.visible and (w != "snow" or (s._fl.visible and main.snow.material_override == s._alt_mat)))
		var neu := await _bilder()
		_tick(false)
		var alt2 := await _bilder()
		# Gegenprobe: ohne die alten Flocken muss das Bild anders sein
		main.snow.visible = false
		var ohne := await _bilder()
		print("      Sekunden: ", Time.get_ticks_msec() / 1000)
		main.snow.visible = true
		_tick(true)
		for i in range(alt.size()):
			var d := _abstand(alt[i], neu[i])
			var r := _abstand(alt[i], alt2[i])
			var f := _abstand(alt[i], ohne[i])
			print("KAMERA %s %s %s: neu gegen alt %.4f (grösster %d) · alt gegen alt %.4f (%d) · ohne alte Flocken %.4f (%d)" % [w, main.vps[i].name, alt[i].get_size(), d.x, d.y, r.x, r.y, f.x, f.y])
			ok("%s: Kamera %d gleich (%.4f)" % [w, i, d.x], d.x <= 0.5)
			if w == "snow" and i == 0:
				ok("Gegenprobe: die alten Flocken sind im Kamerabild", f.y > 20)
	paused = false
	Engine.time_scale = 1.0


# ---- Stufe 2 ---------------------------------------------------------------------------------------------------------------
func _karte_da() -> void:
	for i in range(300):
		await _warten(0.1)
		if s._da and i > 3 and s._key != "":
			return


func _schichten() -> int:
	var n := 0
	for g in main.scene_parent.find_children("*", "GeometryInstance3D", true, false):
		if (g as GeometryInstance3D).material_overlay != null and s.dinge != null and s.dinge._unser(g):
			n += 1
		if s._blume_mat != null and (g as GeometryInstance3D).material_override == s._blume_mat:
			n += 1
	return n


func _anderer_platz() -> void:
	"""dieselbe Szene an einem anderen Platz (Bergtal, Schlafplatz): das alte Tal ist weg, die Karte muss neu gerechnet sein"""
	main.bt_spot = "biwak"
	main.set_scene("bergtal")
	await _warten(0.02)
	s._hohl_nah()
	s._process(0.02)
	ok("Bergtal, anderer Schlafplatz: das neue Tal gilt", s._bt == main.scenes.data["bergtal"])
	await _karte_da()
	var fehl := 0.0
	for i in range(0, 60, 7):
		var c: Vector2i = s._mitte + Vector2i(i - 30, 20 - i)
		var j: int = ((c.y & (s.N - 1)) * s.N + (c.x & (s.N - 1))) * 4
		fehl = maxf(fehl, absf(s._k[j] + s._y0 - float(main.ground_y(c.x * 0.5, c.y * 0.5))))
	ok("Bergtal, anderer Schlafplatz: Karte passt zum Boden (%.3f)" % fehl, s._da and fehl < 0.01)
	main.bt_spot = "huette"


func _stufe2() -> void:
	main.set_scene("camping")
	main.weather = "clear"
	main.wetter.snow_cm = 25.0
	main.wind = 8.0
	main.set_hour(13.0)
	main._sun_cache = [-1.0, Vector2.ZERO]
	await _karte_da()
	# Glitzern, Schneefegen
	s._lage()
	ok("Glitzern bei Sonne (%.2f)" % s._glitzern(), s._glitzern() > 0.5)
	ok("kein Schneefegen bei 8 km/h", s.fegen == 0.0)
	main.wind = 45.0
	s._lage()
	ok("Schneefegen bei 45 km/h, auch ohne Schneefall (%.2f)" % s.fegen, s.fegen > 0.8)
	main.weather = "snow"
	ok("kein Glitzern bei Schneefall", s._glitzern() == 0.0)
	main.weather = "clear"
	main.set_hour(23.0)
	main._sun_cache = [-1.0, Vector2.ZERO]
	ok("kein Glitzern in der Nacht", s._glitzern() == 0.0)
	main.set_hour(13.0)
	main._sun_cache = [-1.0, Vector2.ZERO]
	main.wind = 8.0
	s._lage()
	# Spuren: Tritt, Reifen, zuschneien
	s.set_process(false)
	s._spuren_tick()
	s._abdruecke.clear()
	s._spur_bild()
	var z: Vector3 = s._zentrum()
	var q := Vector3(z.x + 3.0, 0.0, z.z + 4.0)
	q.y = main.ground_y(q.x, q.z)
	s.tritt(q, 0.4, false)
	ok("Tritt drückt den Schnee ein (%.2f)" % s.gespurt(q.x, q.z), s.gespurt(q.x, q.z) > 0.9)
	var n0: int = s._abdruecke.size()
	for i in range(8):
		var p := Vector3(z.x - 3.0 + i * 0.5, 0.0, z.z - 4.0)
		p.y = main.ground_y(p.x, p.z)
		s._rillen("test", p, 0.78, 0.1)
	ok("ein Auto zieht zwei Rillen", s._abdruecke.size() == n0 + 14 and s.gespurt(z.x - 1.0, z.z - 4.78) > 0.8 and s.gespurt(z.x - 1.0, z.z - 3.22) > 0.8
			and s.gespurt(z.x - 1.0, z.z - 4.0) < 0.05)
	s._fuell += 50.0
	ok("nach etwas Neuschnee halb gefüllt (%.2f)" % s.gespurt(q.x, q.z), s.gespurt(q.x, q.z) > 0.35 and s.gespurt(q.x, q.z) < 0.65)
	s._fuell += 60.0
	for i in range(20):
		s._spuren_tick()
	ok("dann ganz zu und vergessen", s.gespurt(q.x, q.z) == 0.0 and s._abdruecke.is_empty())
	s._fuell += 190.0                                      # die Uhr läuft im Kreis: nichts darf wieder auftauchen
	ok("und bleibt zu", s.gespurt(q.x, q.z) == 0.0)
	s.set_process(true)
	# der Mover räumt um sich nur wenig und lässt Rillen zurück
	main.mover_on = true
	for i in range(40):
		main.mw["drive"] = {"l": 1.0, "r": 0.95}
		main.mw_t = main.now()
		await _warten(0.1)
	main.mw["drive"] = {"l": 0.0, "r": 0.0}
	var weg: float = main.rig.global_position.distance_to(Vector3(0.0, main.rig.global_position.y, 0.0))
	ok("Mover gefahren (%.1f m), Rillen (%d)" % [weg, s._abdruecke.size()], weg > 1.0 and s._abdruecke.size() >= 4)
	ok("beim Fahren kleiner freier Kreis (%.2f)" % s._kopf_r.x, s._kopf_r.x < 0.8)
	main.mover_on = false
	# Regler Schneehöhe
	var letzte := -1.0
	var steigt := true
	for cm in [0.0, 5.0, 12.0, 30.0, 60.0]:
		main.wetter.snow_cm = cm
		s._lage()
		var t: float = s.tiefe(-15.9, -20.2)
		steigt = steigt and t >= letzte and t <= 0.4501
		letzte = t
	ok("Regler 0 bis 60 cm: an der Hecke nie weniger, höchstens 45 cm (%.2f)" % letzte, steigt)
	# Winter aus und wieder ein
	for i in range(100):
		await _warten(0.1)
		if s.dinge == null or s.dinge.fertig():
			break
	ok("Schichten angelegt (%d)" % _schichten(), _schichten() > 5)
	main.wetter.snow_cm = 0.0
	main.jahreszeiten.set_mode("sommer")
	main.jahreszeiten.snow_mode = "off"
	main._update_sky()
	main.wetter._snow(0.0)
	s._lage()
	ok("Sommer: alles weg (%d Schichten, %.2f)" % [_schichten(), s.offen], not s._an and _schichten() == 0 and s.tiefe(-15.9, -20.2) == 0.0)
	_winter()
	main.wetter._snow(0.0)
	s._lage()
	await _karte_da()
	ok("wieder Winter: alles da", s._an and s._da and s._aussen.visible)
	# Szenenwechsel mitten im Gehen
	main.explore.frei_erkunden()
	await _warten(0.5)
	if main.explore.person_on():
		main.explore.person.test_walk(Vector2(1, 0), 3.0, true)
		await _warten(0.8)
	main.set_scene("garten")
	await _karte_da()
	ok("Szenenwechsel im Gehen: neue Karte (%s)" % s.info(), s._an and s._da and s._key.begins_with("garten"))
	main.explore.set_on(false)
	# leichte Fassung
	main.set_grafik_mode("lite")
	main.weather = "snow"
	s._lage()
	await _karte_da()
	for i in range(20):
		s._flocken(0.02)
	ok("leicht: kleines Netz, kleine Karte", bool(s.info()["leicht"]) and s._innen == null and s._k.size() == 64 * 64 * 4 and s._spur.get_width() == 256)
	ok("leicht: 900 Flocken", s._fl != null and (s._fl.mesh as ArrayMesh).surface_get_array_len(0) == 900 * 4)
	ok("leicht: kein Glitzern", s._glitzern() == 0.0)
	z = s._zentrum()
	q = Vector3(z.x + 2.0, main.ground_y(z.x + 2.0, z.z), z.z)
	s._dazu([Vector2(q.x, q.z), 0.0, 0, 0.12, Vector2(q.x, q.z), s._fuell])
	var rand := 0.0
	for y in range(0, 256):
		for x in range(0, 256):
			rand = maxf(rand, s._spur.get_pixel(x, y).g)
	ok("leicht: Spur ohne Rand", s.gespurt(q.x, q.z) > 0.5 and rand == 0.0)
	main.set_grafik_mode("normal")
	main.weather = "clear"
	s._lage()
	main.set_scene("camping")
	await _karte_da()
	ok("zurück auf normal", not bool(s.info()["leicht"]) and s._innen != null and s._da)
