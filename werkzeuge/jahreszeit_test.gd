extends SceneTree
## Test «Jahreszeit» im Simulator (Nr. sim-58), echte Welt, ohne Bild:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/jahreszeit_test.gd" -- --no-update --no-tour
## Geprüft: der Schieber unter der Szene (Datum, «Wie heute», alte ids als Alias, gespeichert), Sonne und Farben fliessen, Schnee kommt im
## Dezember und taut gegen März auch bei Wärme, alter Schnee verschwindet beim Wechsel, selbst gemachter bleibt, Geschichten behalten ihren
## Monat, das Bergtal baut sich neu auf. Ende: «Jahreszeit-Test OK» oder «SCRIPT ERROR: Jahreszeit-Test: …».

const T = preload("res://scripts/i18n.gd")
const JZ = preload("res://scripts/jahreszeiten.gd")
const Farben = preload("res://scripts/colors.gd")
var main
var errs := []
var n_ok := 0


func ok(was: String, gut: bool) -> void:
	if gut:
		n_ok += 1
		print("  ok ", was)
	else:
		errs.append(was)
		print("  FEHLER ", was)


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func bis(c: Callable, s := 5.0) -> bool:
	var e := Time.get_ticks_msec() + int(s * 1000.0)
	while Time.get_ticks_msec() < e and not c.call():
		await process_frame
	return c.call()


func liegt() -> float:
	return float(main.grass_mat.get_shader_parameter("snow_amount"))


func _initialize() -> void:
	for f in ["simulator_settings.json", "jahreszeiten.json"]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path("user://" + f))
	main = load("res://main.tscn").instantiate()
	main.news_popup = false
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func _run() -> void:
	RenderingServer.render_loop_enabled = false
	await wait(2.0)
	main.eco_idle = false
	main.set_scene("camping")
	await wait(1.5)
	main.weather = "clear"
	main.ambient = 14.0
	var c: Dictionary = main.controls.filter(func(x): return x.id == "jahr_tag")[0]
	var ids: Array = main.controls.map(func(x): return x.id)
	ok("unter der Szene: «Wie viel los ist», Haken, dann der Schieber, 1 bis 365", c.type == "slider" and c.group == "Szene" and int(c.extra["min"]) == 1 and int(c.extra["max"]) == 365 and ids.find("jahr_tag") == ids.find("scene") + 3 and ids.find("laden_zu") == ids.find("scene") + 2 and ids.find("besuch_stufe") == ids.find("scene") + 1 and "jahr_tag" in main.SIMPLE_IDS)
	ok("die alten Einträge bleiben nur noch für Befehle", ["season", "jz_mode", "jahreszeit"].all(func(i): return main.controls.filter(func(x): return x.id == i)[0].extra.get("alias", "") == "jahr_tag"))
	ok("der Schalter «ohne Jahreszeit» ist noch erreichbar", not main.ALIAS_IDS.has("seasons_on"))
	c["set"].call(288)
	ok("Datum und Jahreszeit stehen darüber (%s)" % c["zeige"].call(288), c["zeige"].call(288) == "15. %s · %s" % [T.t("Oktober"), T.t("Herbst")] and main.day_of_year() == 288 and main.season == "10")
	ok("Tag und Monat werden gespeichert", "season_day" in main.KEEP and "season" in main.KEEP)
	var text := main.ui_items.filter(func(e): return e[1] == "Jahreszeit") as Array
	ok("im Bedienfeld mit der Taste «Wie heute»", text.size() == 1 and text[0][0].find_child("jahr_tag_taste", true, false) != null)
	var l1: float = main.jahreszeiten.sun_times()["day_h"]
	c["set"].call(172)
	ok("Tageslänge ändert sich mit (%.1f → %.1f h)" % [l1, main.jahreszeiten.sun_times()["day_h"]], main.jahreszeiten.sun_times()["day_h"] > l1 + 3.0)
	var g0: Color = Farben.farben(Farben.GRASS, 105)[0]
	ok("Farben: am 15. genau der Monat, dazwischen fliessend", g0.is_equal_approx(Farben.GRASS[4][0]) and Farben.farben(Farben.GRASS, 90)[0] != Farben.GRASS[3][0] and Farben.farben(Farben.GRASS, 90)[0] != g0)
	var sprung := 0.0
	for d in range(1, 366):
		var a: Color = Farben.farben(Farben.GRASS, d)[0]
		var b: Color = Farben.farben(Farben.GRASS, d % 365 + 1)[0]
		sprung = maxf(sprung, maxf(absf(a.r - b.r), maxf(absf(a.g - b.g), absf(a.b - b.b))))
	ok("nirgends ein Sprung, auch nicht über Neujahr (%.4f)" % sprung, sprung < 0.01)
	c["set"].call(105)
	await wait(0.7)
	ok("die Wiese bekommt die Farbe", (main.grass_mat.get_shader_parameter("grass") as Color).is_equal_approx(Farben.GRASS[4][0]))
	ok("Schnee-Kurve: Anfang Dezember wenig, Weihnachten voll, März weg", JZ.snow_k(330) == 0.0 and JZ.snow_k(342) > 0.0 and JZ.snow_k(342) < 0.6 and JZ.snow_k(360) == 1.0
			and JZ.snow_k(20) == 1.0 and JZ.snow_k(60) < 0.6 and JZ.snow_k(75) == 0.0)
	c["set"].call(20)
	ok("Januar bei 14 °C: Schnee liegt", await bis(func(): return liegt() > 0.7, 3.0))
	main.jahreszeiten.snow_mode = "off"
	ok("Abstellen geht", await bis(func(): return liegt() == 0.0, 3.0))
	main.jahreszeiten.snow_mode = "auto"
	main.wetter.snow_cm = 20.0
	c["set"].call(200)
	ok("Wechsel in den Sommer: auch alter Schnee ist weg", await bis(func(): return liegt() == 0.0 and main.wetter.snow_cm == 0.0, 3.0))
	main.ambient = -5.0
	main.wetter.snow_cm = 20.0
	var da: bool = await bis(func(): return liegt() > 0.7, 15.0)    # der Himmel rechnet alle 0,5 s, auf einem vollen Testrechner später
	await wait(1.2)                                          # … und er bleibt auch
	ok("danach selbst gemachter Schnee bleibt liegen (%.1f cm, Decke %.2f)" % [main.wetter.snow_cm, liegt()], da and main.wetter.snow_cm > 19.0 and liegt() > 0.7)
	main.ambient = 14.0
	main.season = "1"
	ok("eine Geschichte setzt ihren Monat: der Tag am Schieber gilt nicht mehr", main.day_of_year() == 15 and not main.tag_gilt())
	main.set_jahrestag(0)
	ok("Wie heute", main.season == "today" and main.season_day == 0)
	main.bt_season = "herbst"
	main.set_scene("bergtal")
	await wait(1.0)
	var bt = main.scenes.data.get("bergtal")
	ok("Bergtal mit fester Jahreszeit", bt != null and bt.season == "herbst")
	c["set"].call(200)
	ok("Bergtal: der Schieber gilt, es baut sich neu auf (Sommer)", await bis(func(): return main.scenes.data.get("bergtal") != null and main.scenes.data["bergtal"].season == "sommer", 60.0) and main.bt_season == "auto")
	c["set"].call(20)
	ok("Bergtal: Winter", await bis(func(): return main.scenes.data.get("bergtal") != null and main.scenes.data["bergtal"].season == "winter", 60.0))
	c["set"].call(40)
	var alt = main.scenes.data.get("bergtal")
	await wait(1.5)
	ok("Bergtal: gleiche Jahreszeit, kein neuer Aufbau", main.scenes.data.get("bergtal") == alt)
	main._cset("season", "7")
	ok("Bergtal: auch der Monat von aussen (MoveEye) baut neu auf", await bis(func(): return main.scenes.data.get("bergtal") != null and main.scenes.data["bergtal"].season == "sommer", 60.0))
	if errs.is_empty():
		print("Jahreszeit-Test OK (%d)" % n_ok)
	else:
		print("SCRIPT ERROR: Jahreszeit-Test: " + " | ".join(errs))
	quit(0 if errs.is_empty() else 1)
