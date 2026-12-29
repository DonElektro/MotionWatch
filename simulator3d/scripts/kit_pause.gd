extends RefCounted
## Nr. sim-62: was in der Pause der Kapitel steht (Karte des Grossvaters, das Feld selbst: spiel_pause.gd) und wann Ziel und Kompass beim
## Gamen nötig sind. kit_hud.gd baut damit sein Menü, neue Kapitel bekommen beides von selbst.

const T = preload("res://scripts/i18n.gd")


static func angaben(kit) -> Dictionary:
	return {"spiel": "kit", "zeile": "", "weiter": func(): kit.pause(false), "ende": func(): kit.zum_menue(),
			"text": func(): return kit.hud._hilfe_text() if kit.hud != null else "", "extras": func(): return extras(kit), "spielstand": true,
			"optionen": {"spiel": [_kinder(kit)]}}


static func extras(kit) -> Array:
	var o := []
	if bool(kit.abschnitt_angebot):                            # steckt fest (kit_abenteuer.gd stecken_s()): der Ausweg, zuoberst und blau
		o.append([T.t("⏭ Zum nächsten Abschnitt springen"), "flag", func(): kit.abschnitt_springen(), true, "abschnitt"])
	o.append([T.t("Zum letzten Checkpoint"), "flag", func(): kit.pause(false); kit.figur.zurueck(), false, "checkpoint"])
	o.append([T.t("Fundbuch"), "book", func(): kit.hud.fundbuch(true), false, "fundbuch_auf"])
	return o


static func _kinder(kit) -> CheckButton:
	var c := CheckButton.new()                                 # ein Schalter: man sieht, was gerade gilt
	c.name = "kindermodus"
	c.text = T.t("Kindermodus")
	c.custom_minimum_size = Vector2(0, 44)
	c.toggled.connect(func(on: bool):
		if on != bool(kit.kinder):
			kit.kinder_umschalten())
	return c


static func lage(kit) -> Dictionary:
	"""spiel_anzeigen.gd: Ziel und Kompass kommen mit einem neuen Ziel, im Stehen und wenn man feststeckt"""
	var a = kit.hund.hund if kit.steuer_maggie and kit.hund != null else kit.figur.a
	return {"wert": kit.ziel_text, "steht": a != null and float(a.cur_speed) < 0.1,
			"wichtig": bool(kit.abschnitt_angebot) and str(kit.main.spiel_anzeigen) != "aus"}
