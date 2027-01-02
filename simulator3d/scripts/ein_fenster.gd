extends Node
## Ein Fenster aufs Mal (Besitzer 23.12.2026: «dass immer nur ein Fenster offen ist»): geht ein grosses Fenster auf, geht das
## vorherige von selbst zu - egal, womit es geöffnet wurde (Maus, Touch, Taste, Controller, /control, MoveEye). Darum schaut
## dieser Teil in jedem Bild, was offen ist, statt jeden Knopf zu kennen; das alte Fenster ist noch im selben Bild weg.
##   GROSS     schliessen sich gegenseitig (Liste in _gross(); neues grosses Fenster = eine Zeile dort)
##   WERKZEUG  «Mein Zuhause bauen»: schliesst beim Öffnen die grossen Fenster, bleibt selbst offen (man baut daneben weiter); ebenso der Rundgang
##   SPIELE    beginnt eine Geschichte / das Roboter-Labor, gehen die grossen Fenster zu (sie kämen sonst danach wieder)
## Nicht dabei, bleibt offen: schwebende Fenster (fenster.gd), der Handy-Simulator, das Bedienfeld, Rückfragen, Datei-Dialoge,
## Pausenmenüs und Karten in einem laufenden Spiel, Update und Testversion. Der Rundgang macht Pause, wenn ein Fenster aufgeht.
## Jeder Eintrag: [id, zustand() -> String ("" = zu; ein anderer Text = ein anderes Fenster am selben Platz), zu()].
## Der Spiel-Assistent merkt sich seine Auswahl (gamewiz.merken). Tests: werkzeuge/ein_fenster_test.gd, /control
## {"action": "ein_fenster"} -> was offen ist und was zuletzt geschlossen wurde.

var main
var _liste: Array = []
var _war := {}                         # id -> Zustand im letzten Bild
var zuletzt: Array = []                # [neu, geschlossen] (Tests, höchstens 20)


func _ready() -> void:
	process_priority = 950                               # nach den Fenstern und handy.gd (900), vor dem Fenster-Wächter (1000)
	_liste = _gross()


func _sichtbar(name_: String) -> String:
	var c = main.get(name_)
	return "auf" if c != null and is_instance_valid(c) and (c as CanvasItem).visible else ""


func _weg(name_: String) -> void:
	var c = main.get(name_)
	if c != null:
		(c as CanvasItem).visible = false


func _an(ja) -> String:
	return "auf" if ja else ""


func _gross() -> Array:
	return [
		["startbild", func(): return _an(main.get("gamen") != null and main.gamen.startbild_offen()), func(): main.gamen.startbild_zu()],   # Nr. sim-62
		# «Mehr» (ein Platz): Anleitung, Über, Selbstdiagnose, Protokoll, Fehler-Hilfe, Spielen, Neu beginnen / Spielstand,
		# Entdeckungen, Werkseinstellungen, Wiederherstellen
		["mehr", func(): return str(main.mehr.win_id) if main.mehr != null else "", func(): main.mehr.close_window()],
		["assistent", func(): return _an(main.gamewiz != null and main.gamewiz.shown and not _tv()), _assistent_zu],
		["grossvater", func(): return _an(main.abenteuer != null and main.abenteuer.shown and not int(main.abenteuer.step) in [4, 6]),
				func(): main.abenteuer.close_ab()],          # (Schritt 4 / 6 = die Tour läuft: das ist das Spiel, kein Fenster)
		["spacemouse", func(): return _an(main.get("spacemouse") != null and main.spacemouse.fenster.offen()), func(): main.spacemouse.fenster.close()],
		["karte", func(): return _sichtbar("karte"), func(): _weg("karte")],
		["vorlagen", func(): return _sichtbar("templates"), func(): _weg("templates")],
		["gegenstaende", func(): return _sichtbar("inventar"), func(): main.inventar.close()],
		["planer", func(): return _sichtbar("planner"), func(): main.planner.open(false)],
		["pruefstand", func(): return _sichtbar("pruef"), func(): main.pruef.open(false)],      # (eine Messung läuft weiter)
		["neu", func(): return _sichtbar("news"), func(): main.news.close(false)],
		["rueckmeldung", func(): return _sichtbar("feedback_dlg"), func(): _weg("feedback_dlg")],
		["bauen", func(): return _an(main.werkstatt_da != null and main.werkstatt_da.is_open()), func(): main.werkstatt_da.close()],
		["kapitel", func(): return _an(main.kit != null and main.kit.waehler_offen()), func(): main.kit.waehler_zu()],
		["held", func(): return _an(main.kit != null and main.kit._start_karte_offen), _held_zu],
		["hospiz", func(): return _an(main.horror != null and not main.horror.running and str(main.horror.phase) != ""),
				func(): main.horror._close_all()],
		["maggie", func(): return _an(main.maggie != null and not main.maggie.running and main.maggie._card != null),
				func(): main.maggie._close_cards()],
		["controller", func(): return _an(_rollen() != null and _rollen().visible), func(): _rollen().visible = false],   # (close() startet ein Spiel)
		["anlernen", func(): return _an(_lernen() != null and _lernen().visible), func(): _lernen().schliessen()],
		["parcours", func(): return _an(main.parcours != null and main.parcours._card != null and main.parcours._card.visible),
				func(): main.parcours._card_hide()],
		["sieger", func(): return _an(_spiel("rules") != null and _spiel("rules").panel != null and _spiel("rules").panel.visible),
				func(): _spiel("rules")._hide_win()],
		["vergleich", func(): return _an(_spiel("cmp") != null and _spiel("cmp")._panel != null and _spiel("cmp")._panel.visible),
				func(): _spiel("cmp")._panel.visible = false],
		["tasten", func(): return _an(main.tasten != null and main.tasten.help_box != null and main.tasten.help_box.visible),
				func(): main.tasten.show_help(false)],
		["handy_blatt", func(): return str(main.handy.cur) if main.handy != null else "", func(): main.handy.close()],
		["handy_gross", func(): return str(main.handy.big_id) if main.handy != null else "",
				func(): main.handy.show_win(str(main.handy.big_id), false)]]


func _tv() -> bool:
	return main.tv != null and bool(main.tv.on)          # der TV-Modus zeigt die Schritte des Assistenten: er bleibt offen


func _rundgang() -> bool:
	return main.mehr != null and main.mehr.tour != null and bool(main.mehr.tour.active)


func _rollen():
	return main.padmap.roles_ui if main.padmap != null else null


func _lernen():
	return main.padlernen.fenster if main.padlernen != null else null


func _spiel(teil: String):
	return main.game.get(teil) if main.game != null else null


func _assistent_zu() -> void:
	main.gamewiz.close_wiz()
	main.gamewiz.merken = true                           # beim nächsten Öffnen geht es mit derselben Auswahl weiter


func _held_zu() -> void:
	var x = main.kit._sk_layer.find_child("zu", true, false) if main.kit._sk_layer != null else null
	if x is Button:
		(x as Button).pressed.emit()                     # ihr eigenes ✕: zurück, nichts beginnt


func spiele() -> String:
	"""welche Geschichte / eigene Welt läuft ("" = keine)"""
	for n in ["kit", "maggie", "horror"]:
		var s = main.get(n)
		if s != null and bool(s.running):
			return n
	return "roboter" if main.roboter_da != null and main.roboter_da.is_open() else ""


func offen() -> Array:
	return _liste.filter(func(e): return str(e[1].call()) != "").map(func(e): return e[0])


func _knoten(id: String) -> Control:
	"""das Fenster selbst (Controller: Auswahl darin); null = keines"""
	match id:
		"startbild":
			return main.gamen.bild
		"mehr":
			return main.mehr.win
		"assistent":
			return main.gamewiz
		"grossvater":
			return main.abenteuer
		"karte":
			return main.karte
		"vorlagen":
			return main.templates
		"gegenstaende":
			return main.inventar
		"planer":
			return main.planner
		"pruefstand":
			return main.pruef
		"neu":
			return main.news
		"rueckmeldung":
			return main.feedback_dlg
		"bauen":
			return main.werkstatt_da.win
		"kapitel":
			return _panel_in(main.kit._wahl_layer)
		"held":
			return _panel_in(main.kit._sk_layer)
		"hospiz":
			return main.horror._card
		"maggie":
			return main.maggie._card
		"controller":
			return _rollen()
		"anlernen":
			return _lernen()
		"parcours":
			return main.parcours._card
		"sieger":
			return _spiel("rules").panel
		"vergleich":
			return _spiel("cmp")._panel
		"tasten":
			return main.tasten.help_box
		"handy_blatt":
			return main.handy.sheet
	return null


func _panel_in(l) -> Control:
	if l != null and is_instance_valid(l):
		for c in l.get_children():
			if c is PanelContainer:
				return c
	return null


func oben() -> Control:
	"""das offene grosse Fenster (es ist immer nur eines), null = keines"""
	for e in _liste:
		if str(e[1].call()) != "":
			var k = _knoten(e[0])
			if k != null and is_instance_valid(k):
				return k
	return null


func oben_id() -> String:
	"""die Kennung des offenen grossen Fensters (Liste _gross()), «» = keines"""
	for e in _liste:
		if str(e[1].call()) != "":
			var k = _knoten(e[0])
			if k != null and is_instance_valid(k):
				return str(e[0])
	return ""


func zu_oben() -> bool:
	"""Esc / Controller B: das offene grosse Fenster zu (der Assistent beginnt danach vorn, wie mit ✕)"""
	if _gamen_zurueck():
		return true
	for e in _liste:
		if str(e[1].call()) != "":
			if e[0] == "assistent":
				main.gamewiz.close_wiz()
			else:
				e[2].call()
			return true
	return false


func _gamen_zurueck() -> bool:
	"""Nr. sim-62: Startbild, und beim Gamen der Spielbereich: dort führt Zurück nicht ins Leere (gamen.gd zurueck)"""
	return main.get("gamen") != null and main.gamen.zurueck()


# Fenster ohne eigene Esc-Taste: hier, an einer Stelle (die anderen räumen beim Schliessen selbst auf)
const ESC := ["vorlagen", "gegenstaende", "planer", "pruefstand", "kapitel", "held", "controller", "parcours", "sieger", "vergleich",
		"handy_blatt", "handy_gross", "maggie"]


func _unhandled_key_input(ev: InputEvent) -> void:
	if not (ev is InputEventKey and ev.pressed and not ev.echo and (ev as InputEventKey).keycode == KEY_ESCAPE) or spiele() != "":
		return
	if str(main.get("place_kind")) != "":
		return                                           # zuerst das Hinstellen beenden (Gegenstände: «Esc = fertig»)
	if _gamen_zurueck():
		get_viewport().set_input_as_handled()
		return
	for e in _liste:
		if e[0] in ESC and str(e[1].call()) != "":
			e[2].call()
			get_viewport().set_input_as_handled()
			return


func fenster_offen() -> bool:
	"""ein grosses Fenster ausser den Blättern / der grossen Ansicht des Handy-Modus selbst"""
	return _liste.any(func(e): return not str(e[0]).begins_with("handy") and str(e[1].call()) != "")


func beschaeftigt() -> bool:
	"""läuft etwas, das ein von selbst kommendes Fenster (Neuigkeiten) unterbrechen würde?"""
	return spiele() != "" or not offen().is_empty() or _tv() or _sichtbar("home_editor") != "" \
			or (main.explore != null and bool(main.explore.on)) or (main.localplay != null and bool(main.localplay.active)) \
			or (main.game != null and str(main.game.round_state) in ["countdown", "play"]) or main.has_meta("trailer") \
			or _rundgang() or (main.get("gamen") != null and main.gamen.an())   # Nr. sim-62: Neuigkeiten und Rundgang erst unter «MoveEye testen»


func neuigkeiten() -> void:
	"""3 s nach dem Start (main_menues.gd): das Fenster «Neu in dieser Version», aber nie über ein Spiel oder ein anderes
	Fenster - dann später, sobald nichts mehr offen ist"""
	var frei := not beschaeftigt()
	while not frei:                                      # (zweimal frei: nach einem Spiel geht zuerst noch «Spielen» auf)
		await get_tree().create_timer(3.0).timeout
		if not beschaeftigt():
			await get_tree().create_timer(3.0).timeout
			frei = not beschaeftigt()
	main.news.check()


func schliesse(ausser := "") -> void:
	for e in _liste:
		if e[0] != ausser and str(e[1].call()) != "":
			zuletzt.append([ausser, e[0]])
			print("ein_fenster: «%s» geht auf, «%s» geht zu" % [ausser if ausser != "" else spiele(), e[0]])
			e[2].call()
	if zuletzt.size() > 20:
		zuletzt = zuletzt.slice(-20)


func _process(_dt: float) -> void:
	var neu := ""
	for e in _liste:                                     # mehrere im selben Bild: das letzte der Liste bleibt
		var z := str(e[1].call())
		if z != "" and z != str(_war.get(e[0], "")):
			neu = e[0]
	var sp := spiele()
	var we := _sichtbar("home_editor") + _an(_rundgang())
	if neu != "":
		schliesse(neu)
	elif (sp != "" and str(_war.get("_spiel", "")) == "") or (we != "" and str(_war.get("_werkzeug", "")) == ""):
		schliesse("")
	if neu != "" and _rundgang():
		main.mehr.tour.stop("later")                     # der Rundgang liegt über allem: Pause, der Schritt bleibt gemerkt
	for e in _liste:
		_war[e[0]] = str(e[1].call())
	_war["_spiel"] = sp
	_war["_werkzeug"] = we


func info() -> Dictionary:
	return {"ok": true, "offen": offen(), "spiel": spiele(), "zuletzt": zuletzt.duplicate(true)}
