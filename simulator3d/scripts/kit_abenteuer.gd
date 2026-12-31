extends Node
## Abenteuer-Kit (Grossvater-Neubau «Die Karte des Grossvaters» im Uncharted-Stil, Besitzer 20.11.2026) – der Rahmen:
## eigene Spielfigur (kit_figur.gd), Kamera-Regie und Filmszenen (kit_regie.gd), schlanker Bildschirm mit Touch-Steuerung
## (kit_hud.gd), Maggie als Begleiterin (kit_maggie.gd), Parcours aus Daten (kit_parcours.gd), Musik-Zustände (klang.gd).
## Inhalt eines Kapitels = eine Daten-Datei (kit_k2_daten.gd): Texte, Parcours, Szenen. Die anderen Spiele können den
## Rahmen später übernehmen (Phase 3 «Abenteuer-Baukasten»).
## Neben dem alten Ablauf (bergtal_abenteuer.gd, Seitenspalte) – Schalter «Neuer Spielmodus (Probe)» im Kapitel-Schritt,
## bis der Besitzer den neuen freigibt.
## Steuerung: PC W A S D / Pfeile, Shift rennen, Leertaste springen / greifen, E / F Aktion, Maus ziehen umschauen, Rad Abstand,
##   Esc Pause / Film überspringen. Controller (padmap.gd liefert die Sticks; seine Geräte gehören solange dem Kit): linker
##   Stick gehen, rechter umschauen, A springen / greifen, X / B Aktion, R2 rennen, Start Pause. Handy / iPad: kit_hud.gd.
## Steuerbefehl {"action": "kit", "do": info | start (rolle, name, szene, kinder, touch, figur_test) | stop | szene (id / n) |
##   eingabe (mv [x, y] Kamera-relativ, run, sprung, aktion, vor, quer, s Sekunden) | setzen (s, q) | aktion (id) |
##   skip | pause (on) | touch (on) | kamera (art, s, q, h, blick) | musik (z) | sag (text, wer) | zustand (z) | maggie (on)}
## Jederzeit Maggie steuern (Besitzer 29.11.2026, 11:51): Taste der Belegung «Person ⇄ Hund» von «Frei erkunden» (Standard H,
##   Controller L3), Knopf «Maggie» (Touch); die Figur folgt. Gesperrt mit Hinweis (maggie_sperre): Filmszenen / Rückblenden,
##   Karte, Klettern / Hängen, Maggie in der Geschichte (gehoben, wartet, im Rucksack), Rätsel des Kapitels (k3.maggie_sperre,
##   Schritt «maggie_sperre»). Die Steuerstellen der Kapitel (Spalt in K2) bleiben, wie sie sind.

const T = preload("res://scripts/i18n.gd")
const Figur = preload("res://scripts/kit_figur.gd")
const Regie = preload("res://scripts/kit_regie.gd")
const Pads = preload("res://scripts/pads.gd")
const Hud = preload("res://scripts/kit_hud.gd")
const Par = preload("res://scripts/kit_parcours.gd")
const Hund = preload("res://scripts/kit_maggie.gd")
const Klang = preload("res://scripts/klang.gd")
const Quality = preload("res://scripts/quality.gd")
const Haltung = preload("res://scripts/figur_haltung.gd")   # posture and water, the same as «Frei erkunden» (22.11.2026)
const ExPerson = preload("res://scripts/explore_person.gd")
const Welt = preload("res://scripts/erkunden_welt.gd")
const BUSY := "Die Karte des Grossvaters (neu)"
const ETasten = preload("res://scripts/erkunden_tasten.gd")   # dieselbe Belegung wie «Frei erkunden» (Person ⇄ Hund)

var main
var daten = preload("res://scripts/kit_k2_daten.gd")
var kapitel := 2
var running := false
var phase := ""                      # laden | spiel | film | pause
var uhr := 0.0                       # own clock (with slow motion)
var figur
var regie
var hud
var par
var hund
var bt
var k3 = null                         # the chapter module (Kapitel 3: kit_k3.gd, Kapitel 4: kit_k4.gd …), same hooks
var weg := PackedVector2Array()
var rolle := "enkelin"
var name_ := ""
var kinder := false
var szene_i := 0
var schritt_i := -1
var schritt := {}
var ziel_text := ""
var _ziel_p = null                   # world point of the goal (compass)
var checkpoint := Vector3.ZERO
var checkpoint_id := ""
var erledigt := {}                   # action id -> true (this run)
var funde := {}
var abzeichen := {}
var merker := {}
var film_move := Vector2.ZERO
var film_hang := false
var film_hang_p := Vector3.ZERO
var film_hang_auf := Vector3.ZERO
var nach_klettern := {}
var musik_z := "explore"
var _sub_bis := 0.0
var _saved := {}
var _layers := {}
var _spaet: Node
var _test := {}                      # tests: {"ein": {...}, "bis": uhr}
var _touch_force := -1
var _pause_vor := ""
var log_: Array = []
var fps_log: Array = []
var _fps_t := 0.0
var steuer_maggie := false
var maggie_gesteuert := false             # 29.11.2026 (Besitzer 11:51): jederzeit Maggie steuern, die Figur folgt (nicht die Steuerstellen)
var _wechsel_wunsch := false
var _belegung = null                 # roboter_steuerung.gd mit den Aktionen von erkunden_tasten.gd (user://erkunden_tasten.json)
var _sperre_meldung_t := -100.0
const MAGGIE_NAH := 25.0             # m: weiter weg wird Maggie zuerst gerufen, dann umgeschaltet (Besitzer 29.11.2026, 17:39)
var _ruf_bis := 0.0                  # > 0: Maggie ist gerufen, der Wechsel wartet bis zu dieser Uhrzeit (uhr)
var _marker: Node3D = null
var _marker_t := 0.0
var _hinweis_i := 0
var _maggie_auto := false
var _halt_t := 0.0
var qte := {}                        # a quick press in a film: {id, text, bis}
var personen := {}                   # film figures: id -> actor (puppet)
var _person_ziel := {}               # id -> world point it walks to
var karte_an := false
var _karte := {}
var fotos := 0


# the released chapters (22.11.2026): the chooser, the chain from chapter to chapter and the homepage tile offer these
const KAPITEL_FERTIG := [1, 2, 3, 4, 5, 6, 7, 8]
const KAPITEL_PROBE := []               # a chapter being built: only control {"do": "start", "kapitel": N} - in no menu, no chain, not saved
const STORY_DATUM := {"year": 2026, "month": 11, "day": 21}  # the story's own day (02.12.2026): sunrise, evening light, night and
                                      # moon look the same all year - before, the real date counted, and from December the K5 sunrise
                                      # was dark. A chapter can have its own day: const DATUM in kit_kN_daten.gd (K6: a summer day).
                                      # K1-K5 were made and checked in November (night at 20:18 in K1), so that is their day.
                                      # «Frei erkunden» and the scenes keep the real date (main.story_datum = {} at stop())
const KETTE_SEK := 5.0                  # the end card counts down, then the next chapter starts
const SS = preload("res://scripts/spielstand.gd")
const Stand = preload("res://scripts/kit_stand.gd")          # 22.12.2026: the progress of the chapters per Spielstand
const PROBE_DATEI := "res://inhalte/grossvater_probe.json"   # only in the probe package of the owner (delete before merging)


static func autostart_ziel(args: PackedStringArray) -> Dictionary:
	"""what the start options ask for: {"an": the Grossvater mode, "kapitel": N (0 = the chapter chooser)}
	--grossvater-neu (browser ?grossvater=1) = the chooser, plus --grossvater-kapitel=N (browser &kapitel=N) = chapter N"""
	var o := {"an": "--grossvater-neu" in args, "kapitel": 0}
	for x in args:
		if str(x).begins_with("--grossvater-kapitel="):
			var n := int(str(x).substr(21))
			o["an"] = true
			o["kapitel"] = n if n in KAPITEL_FERTIG else 0          # (a chapter that is not out yet: the chooser)
	return o


static func autostart_pruefen(m) -> void:
	"""the start options --grossvater-neu (browser: …?grossvater=1) open the chapter chooser, --grossvater-kapitel=N
	(browser: …?grossvater=1&kapitel=N) starts chapter N - the hero card first when no hero is saved. The probe package of the
	owner: res://inhalte/grossvater_probe.json ({"autostart": true}) starts like --grossvater-neu"""
	var alle := OS.get_cmdline_args() + OS.get_cmdline_user_args() + preload("res://scripts/web.gd").args()
	var ziel := autostart_ziel(alle)
	var an := bool(ziel["an"])
	if not an and FileAccess.file_exists(PROBE_DATEI):
		var j = JSON.parse_string(FileAccess.get_file_as_string(PROBE_DATEI))
		an = j is Dictionary and bool(j.get("autostart", false))
		if an and "--no-tour" in OS.get_cmdline_user_args():
			return                                         # (tests and CI start with --no-tour: the file alone never starts them)
	if not an:
		return
	await m.get_tree().create_timer(3.0).timeout          # the start of the simulator first (scene, panel, news)
	if m.get("news") != null and m.news.has_method("weichen"):
		m.news.weichen()                                    # (comes back on the start view)
	var k = ensure(m)
	if k.running:
		return
	var o := {"kapitel": int(ziel["kapitel"])}
	for x in alle:
		if str(x).begins_with("--kit-name="):
			o["name"] = str(x).substr(11)                   # (tests: a name = no hero card)
		elif str(x).begins_with("--kit-szene="):
			o["szene"] = str(x).substr(12)
			if int(o["kapitel"]) == 0:
				o["kapitel"] = 2                            # (the old phone tests: a scene of chapter 2)
	k.grossvater(o)


static func ensure(m):
	if m.get("kit") == null or not is_instance_valid(m.kit):
		var k = load("res://scripts/kit_abenteuer.gd").new()
		k.main = m
		k.name = "kit_abenteuer"
		m.add_child(k)
		m.kit = k
	return m.kit


func _ready() -> void:
	process_priority = -20                                   # before the actors: the wishes of the figure
	_spaet = Node.new()
	_spaet.name = "kit_spaet"
	_spaet.process_priority = 95                             # after the actors: height, walls, the camera
	_spaet.set_script(preload("res://scripts/kit_spaet.gd"))
	_spaet.set("kit", self)
	add_child(_spaet)


func spielt() -> bool:
	return running and phase in ["spiel", "film"]


func tx(s: String) -> String:
	"""a text of the data in the current language with the placeholders of the role"""
	var d: Dictionary = daten.bezug(rolle)
	d["name"] = name_
	var bz := str(d["bezug"])
	d["bezug"] = T.t(bz)
	d["lia_bezug"] = T.t(str(d["lia_bezug"]))
	if s.contains("{sitz_taste}"):                            # 22.12.2026: the hint names the button of the device in use
		d["sitz_taste"] = T.t("Aktion") + {"touch": "", "pad": " / 3" if Pads.maus_vorn else " / ✚ ←"}.get(geraet(), " / X")
	return T.t(s, d)


var eingabe_geraet := "tasten"          # tasten | pad: what was used last (eingabe())


func geraet() -> String:
	"""the device in use: touch | pad | tasten (hints and the action prompt name its buttons)"""
	return "touch" if touch_an() else eingabe_geraet


func taste_text(was: String) -> String:
	"""the button of «aktion» / «sprung» on the device in use, "" with touch (its buttons carry their names)"""
	match geraet():
		"touch":
			return ""
		"pad":
			if Pads.maus_vorn:
				return "4" if was == "sprung" else "3"
			var ps: bool = ETasten.Steu.ps_erkannt(main)
			if was == "sprung":
				return "✕" if ps else "A"
			return "□" if ps else "X"
	return T.t("Leertaste") if was == "sprung" else "E"


func prompt_extra() -> String:
	"""an action of the chapter module where the figure itself has none (Kapitel 5: sit down beside Lia)"""
	return str(k3.prompt()) if k3 != null and k3.has_method("prompt") else ""


# =======================================================================================================================
# start / stop
# =======================================================================================================================
signal start_gewaehlt


func start(o := {}) -> void:
	if running:
		stop()
	kapitel = clampi(int(o.get("kapitel", 2)), 1, int(KAPITEL_FERTIG.max()))   # Phase 2 (21.11.2026): the chapter's data file
	if int(o.get("kapitel", 2)) in KAPITEL_PROBE:
		kapitel = int(o["kapitel"])
	daten = load("res://scripts/kit_k%d_daten.gd" % kapitel)
	szene_i = 0                                              # (the scene of the chapter before: a shorter one - 20 → 8, Kapitel 6 → 7 - does not have it)
	if not o.has("name") and not bool(o.get("figur_test", false)):
		var w: Dictionary = await _start_karte(str(o.get("rolle", "tochter")), "Nina")   # the owner: «Nina» as the default name
		if w.is_empty():
			return                                          # («✕» on the card: no game)
		o = o.duplicate()
		o["rolle"] = w["rolle"]
		o["name"] = w["name"]
		held_speichern(str(w["rolle"]), str(w["name"]))
	rolle = str(o.get("rolle", "enkelin"))
	if not rolle in daten.ROLLEN:
		rolle = "enkelin"
	name_ = str(o.get("name", "")).strip_edges().left(16)
	if name_ == "":
		name_ = T.t(str(daten.ROLLE_NAME[rolle]))
	kinder = bool(o.get("kinder", main.get("kids_on") == true))
	kette = bool(o.get("kette", true))
	stand_merken = bool(o.get("speichern", true)) and not bool(o.get("figur_test", false)) and not kapitel in KAPITEL_PROBE
	if o.has("touch"):
		_touch_force = 1 if bool(o["touch"]) else 0
	running = true
	phase = "laden"
	uhr = 0.0
	erledigt = {}
	funde = {}
	merker = {}
	abzeichen = {}
	_saved = {"hour": main.hour(), "speed": main.speed, "weather": main.weather, "auto": main.auto_visitors, "bt_events": main.bt_events,
			"bt_season": main.bt_season, "bt_spot": main.bt_spot, "bt_free": (main.bt_free as Array).duplicate(), "bt_bed": main.bt_bed,
			"scene": main.scene}
	if main.maggie != null and bool(main.maggie.running):
		main.maggie.stop()
	if main.explore != null and main.explore.on:
		main.explore.set_on(false)
	if main.abenteuer != null:
		main.abenteuer.close_ab()
	if main.mehr != null:
		main.mehr.close_menu()
	main.auto_visitors = false
	main.bt_events = false
	main.bt_season = "sommer"
	_saved["story_datum"] = (main.story_datum as Dictionary).duplicate() if main.get("story_datum") != null else {}
	if main.has_method("set_story_datum"):
		main.set_story_datum(story_datum())                # the chapter's day, whatever the real date is
	main.bt_spot = "frei"
	main.bt_free = [daten.LAGER.x, daten.LAGER.y, 0.0]
	main.bt_bed = "bivy"
	_saved["bt_wall"] = main.get("bt_wall")
	if main.get("colors") != null:
		_saved["nass"] = [main.colors.wetness, main.colors.puddle]
	if main.env != null:                                      # light and colour (21.11.): own tone values, back at stop()
		_saved["tone"] = [main.env.tonemap_mode, main.env.tonemap_exposure, main.env.tonemap_white, main.env.glow_intensity]
	if main.get("bt_wall") != null:
		main.bt_wall = false                                  # no wind wall at the camp: it filled the IR shots (polish 21.11.)
	main.set_scene("bergtal")
	await get_tree().process_frame
	await get_tree().process_frame
	if not running:
		return
	bt = main.scenes.data.get("bergtal", null) if main.scenes != null else null
	if bt == null:
		main.start_info = T.t("Das Bergtal fehlt – das Abenteuer braucht die Szene Bergtal.")
		stop()
		return
	var st0: Dictionary = daten.get_script_constant_map().get("START", {})
	main.weather = str(st0.get("wetter", "clear"))
	main.set_hour(float(st0.get("stunde", 10.5)))
	main._set_speed(0.0)
	_trocken_bei_klar()
	par = Par.new()
	if not par.binden(main, daten):
		stop()
		return
	bt.s.root.add_child(par)
	par.bauen()
	par.ab_szene = func(id: String) -> bool:                # an action only from this scene on («ab_szene» in AKTIONEN)
		for i in range(daten.SZENEN.size()):
			if str(daten.SZENEN[i]["id"]) == id:
				return szene_i >= i
		return true
	_decke_boden = {}
	for dc in daten.get_script_constant_map().get("DECKEN", []):
		decke_bei(par.welt(float(dc["s"]), float(dc["q"])), 0.0)   # (the floor measured now, while no level is on)
	weg = par.weg_punkte()
	figur = Figur.new(self)
	figur.kinder = kinder
	var cp: Array = daten.CHECKPOINTS["start"]
	figur.bauen(rolle, par.welt(float(cp[0]), float(cp[1])), par.yaw_achse())
	figur.geh_zu("boden")
	hund = Hund.new()
	hund.main = main
	bt.s.root.add_child(hund)
	if not hund.starten(self):
		hund.queue_free()
		hund = null
	else:
		hund.setzen_welt(par.welt(float(cp[0]) - 1.5, float(cp[1]) + 1.2))
	regie = Regie.new(self)
	hud = Hud.new(self)
	add_child(hud)
	hud.set_touch(touch_an())
	_layers_aus()
	var modul_pfad := "res://scripts/kit_k%d.gd" % kapitel   # Kapitel 3+: the chapter's own parts (same hooks; «k3» = the module)
	if ResourceLoader.exists(modul_pfad):                    # (after _layers_aus: its own layer stays visible)
		k3 = load(modul_pfad).new(self)
		add_child(k3)
		k3.bauen()
	land = preload("res://scripts/schlucht_optik.gd").einbauen(self)   # Kapitel 2, 4, 5: the picture in the style of Kapitel 7 (or null)
	checkpoint_setzen("start")
	regie.hinter_figur()
	phase = "spiel"
	var sz := str(o.get("szene", ""))
	var n := 0
	for i in range(daten.SZENEN.size()):
		if str(daten.SZENEN[i]["id"]) == sz or str(i + 1) == sz:
			n = i
	if bool(o.get("figur_test", false)):
		szene_i = -1                                        # tests: just the figure, no scene
		ziel_text = tx("Folge dem Bach durch die Schlucht")
		return
	if bool(o.get("weiter", false)):
		Stand.laden_in(self, n)                             # «Weiterspielen»: what was done / found up to this scene
	if n > 0:
		_wetter_nachholen(n)
	szene_starten(n)


var _sk_layer: CanvasLayer = null


func _start_karte(rolle0: String, name0: String) -> Dictionary:
	"""before the start: who you are (Enkelin, Enkel, Tochter, Sohn - 14–16 years) and your name"""
	var UI = preload("res://scripts/ui_style.gd")
	_sk_layer = CanvasLayer.new()
	_sk_layer.layer = 116
	add_child(_sk_layer)
	var bg := ColorRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.02, 0.03, 0.05, 0.82)
	_sk_layer.add_child(bg)
	var pc := PanelContainer.new()
	pc.theme = UI.theme()
	pc.add_theme_stylebox_override("panel", UI.box(Color(0.06, 0.08, 0.11, 0.97), Color(1, 0.8, 0.45, 0.7), 16, 20, 1))
	_sk_layer.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	pc.add_child(v)
	var t := Label.new()
	t.text = T.t("Die Karte des Grossvaters") + " · " + T.t("Kapitel %d") % kapitel + "\n" + T.t(str(daten.TITEL))
	t.add_theme_font_size_override("font_size", 22)
	t.add_theme_color_override("font_color", Color(1, 0.88, 0.6))
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART         # 22.12.2026: phone upright - the «✕» lay on the number of the chapter
	t.custom_minimum_size.x = clampf(get_viewport().get_visible_rect().size.x - 130.0, 180.0, 390.0)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var kopf := HBoxContainer.new()
	v.add_child(kopf)
	kopf.add_child(t)
	var weg_x := Button.new()                               # its own «✕» beside the title: back, nothing starts (the ✕ of
	weg_x.name = "zu"                                       # fenster_waechter.gd only hid the card, the screen stayed dark)
	weg_x.text = "✕"
	weg_x.tooltip_text = T.t("Schliessen")
	weg_x.custom_minimum_size = Vector2(44, 44)
	weg_x.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	kopf.add_child(weg_x)
	var l := Label.new()
	l.text = T.t("Wer bist du? (14–16 Jahre)")
	v.add_child(l)
	var wahl := {"rolle": rolle0 if rolle0 in daten.ROLLEN else "tochter"}
	var row := HFlowContainer.new()
	row.add_theme_constant_override("h_separation", 8)
	v.add_child(row)
	var knoepfe := {}
	for r in daten.ROLLEN:
		var b := Button.new()
		b.text = T.t(str(daten.ROLLE_NAME[r]))
		b.toggle_mode = true
		b.custom_minimum_size = Vector2(110, 44)
		b.button_pressed = r == wahl["rolle"]
		var rr: String = r
		b.pressed.connect(func():
			wahl["rolle"] = rr
			for k2 in knoepfe:
				(knoepfe[k2] as Button).button_pressed = k2 == rr)
		row.add_child(b)
		knoepfe[r] = b
	if preload("res://scripts/kit_aussehen.gd").eigene(main):   # 3.129.0: who has made an own figure plays with it
		var le_ := UI.small(T.t("Deine eigene Figur spielt mit. Geschlecht und Alter kommen von der Rolle."), UI.TXT)
		le_.name = "eigene_figur"
		le_.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		le_.custom_minimum_size.x = 300.0
		v.add_child(le_)
	var l2 := Label.new()
	l2.text = T.t("Dein Name")
	v.add_child(l2)
	var le := LineEdit.new()
	le.text = name0
	le.max_length = 16
	le.custom_minimum_size = Vector2(300, 44)
	v.add_child(le)
	var los := Button.new()
	los.text = T.t("Los geht's! ›")
	los.custom_minimum_size = Vector2(300, 50)
	UI.primary(los)
	los.pressed.connect(func(): start_gewaehlt.emit())
	weg_x.pressed.connect(func():
		wahl["zu"] = true
		start_gewaehlt.emit())
	le.text_submitted.connect(func(_t): start_gewaehlt.emit())
	v.add_child(los)
	var place := func():
		var s := get_viewport().get_visible_rect().size
		pc.size = Vector2.ZERO
		pc.position = (s - pc.get_combined_minimum_size()) * 0.5
	place.call_deferred()
	get_tree().process_frame.connect(func(): if is_instance_valid(pc): place.call(), CONNECT_ONE_SHOT)   # (the wrapped title)
	_start_karte_offen = true
	await start_gewaehlt
	_start_karte_offen = false
	if wahl.has("zu"):
		_sk_layer.queue_free()
		_sk_layer = null
		return {}
	wahl["name"] = le.text.strip_edges() if le.text.strip_edges() != "" else name0
	_sk_layer.queue_free()
	_sk_layer = null
	return wahl


var _start_karte_offen := false
var stand_merken := true                 # the progress is saved (kit_stand.gd; a start with "speichern": false does not)
var kette := true                        # at the end the next chapter follows (tests of one chapter: "kette": false)


# ---- the chapters one after the other (22.11.2026): the hero, the chooser, the chain ----------------------------------------
func _film_stellt_uhr(sz: Dictionary) -> bool:
	for e in ((sz.get("schritte", [{}]) as Array)[0] as Dictionary).get("film", []):
		if str(e.get("k", "")) == "zeit":
			return true
	return false


func _datum_setzen() -> void:
	"""the day of the scene (sun, moon), see story_datum()"""
	if main.has_method("set_story_datum") and main.get("story_datum") != story_datum():
		main.set_story_datum(story_datum())


func _trocken_bei_klar() -> void:
	"""Kapitel 1 and 3 (owner 24.12.2026: «Boden trocken und die Sonne scheint»): the clock of the story stands still, so the ground
	never dried after the rain (white from the sky). With clear weather it is dry; stop() gives back what was before"""
	if main.weather == "clear" and main.get("colors") != null and bool(daten.get_script_constant_map().get("KLAR_TROCKEN", false)):
		main.colors.wetness = 0.0
		main.colors.puddle = 0.0


func _wetter_nachholen(n: int) -> void:
	"""a jump to scene n («Weiterspielen», tests) leaves out the films before it - and with them their weather and hour: Kapitel 1 went on
	in the rain of its first scene. The last ones of the scenes before count (only chapters with KLAR_TROCKEN)"""
	if not bool(daten.get_script_constant_map().get("KLAR_TROCKEN", false)):
		return
	var st0: Dictionary = daten.get_script_constant_map().get("START", {})
	var w := str(st0.get("wetter", "clear"))
	var h := float(st0.get("stunde", 10.5))
	for i in range(clampi(n, 0, daten.SZENEN.size())):
		for s in daten.SZENEN[i]["schritte"]:
			for e in (s as Dictionary).get("film", []):
				if str(e.get("k", "")) == "wetter":
					w = str(e.get("w", "clear"))
				elif str(e.get("k", "")) == "zeit":
					h = float(e.get("h", h))
	main.weather = w
	main.set_hour(h)
	_trocken_bei_klar()


static func kapitel_liste() -> Array:
	"""the chapters one can play (the chooser, the homepage tile)"""
	return KAPITEL_FERTIG.duplicate()


func story_datum() -> Dictionary:
	"""the day of the chapter (sun, moon): DATUM of its data file, else STORY_DATUM; DATUM_SZENEN {scene: day} for single scenes
	(24.12.2026: Kapitel 1 and 3 have the sun of a summer day, their evenings keep the light they had)"""
	var km: Dictionary = daten.get_script_constant_map() if daten != null else {}
	var d = km.get("DATUM", null)
	if szene_i >= 0 and daten != null and szene_i < daten.SZENEN.size():
		d = (km.get("DATUM_SZENEN", {}) as Dictionary).get(str(daten.SZENEN[szene_i]["id"]), d)
	return (d as Dictionary).duplicate() if d is Dictionary and not (d as Dictionary).is_empty() else STORY_DATUM.duplicate()


static func naechstes_kapitel(n: int) -> int:
	"""the released chapter after n, -1 after the last one («Fortsetzung folgt»)"""
	for k in KAPITEL_FERTIG:
		if int(k) > n:
			return int(k)
	return -1


static func held() -> Dictionary:
	"""the saved hero {rolle, name} of this game state ({} = none yet: the hero card comes first)"""
	var h = SS.setting("k_held", {})
	if h is Dictionary and str(h.get("rolle", "")) != "" and str(h.get("name", "")).strip_edges() != "":
		return h
	return {}


static func held_speichern(rolle_: String, name__: String) -> void:
	SS.set_setting("k_held", {"rolle": rolle_, "name": name__.strip_edges().left(16)})


func grossvater(o := {}) -> void:
	"""the one way into the story (homepage tile, start options, Steuerbefehl, the story card): kapitel N > 0 starts that
	chapter, 0 opens the chooser. The hero card comes first when no hero is saved (or held_neu)."""
	var n := int(o.get("kapitel", 0))
	var h := held()
	if n > 0 and not n in KAPITEL_FERTIG:
		n = 0
	if n == 0:
		if h.is_empty() and not o.has("name"):
			daten = load("res://scripts/kit_k1_daten.gd")
			kapitel = 1
			var w: Dictionary = await _start_karte(str(o.get("rolle", "tochter")), "Nina")
			if w.is_empty():
				return
			held_speichern(str(w["rolle"]), str(w["name"]))
		waehler(o)
		return
	var s := o.duplicate()
	s["kapitel"] = n
	if not s.has("name") and not bool(o.get("held_neu", false)) and not h.is_empty():
		s["rolle"] = h["rolle"]
		s["name"] = h["name"]
	elif not s.has("rolle") and not h.is_empty():
		s["rolle"] = h["rolle"]
	s.erase("held_neu")
	start(s)


var _wahl_layer: CanvasLayer = null


func waehler_offen() -> bool:
	return _wahl_layer != null and is_instance_valid(_wahl_layer)


func waehler(o := {}) -> void:
	"""the chapter chooser: «Ganzes Spiel ab Kapitel 1», a button for every released chapter, «Held wählen», «Schliessen»
	(22.12.2026: the chapters scroll, «Weiterspielen» and «Schliessen» always stay in the picture - phone across 270 … 540 high)"""
	waehler_zu()
	var UI = preload("res://scripts/ui_style.gd")
	_wahl_layer = CanvasLayer.new()
	_wahl_layer.layer = 116
	add_child(_wahl_layer)
	var bg := ColorRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.02, 0.03, 0.05, 0.82)
	_wahl_layer.add_child(bg)
	var pc := PanelContainer.new()
	pc.theme = UI.theme()
	pc.add_theme_stylebox_override("panel", UI.box(Color(0.06, 0.08, 0.11, 0.97), Color(1, 0.8, 0.45, 0.7), 16, 20, 1))
	_wahl_layer.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	pc.add_child(v)
	var kopf := VBoxContainer.new()                          # title and hero (low screens: they scroll with the chapters)
	kopf.add_theme_constant_override("separation", 6)
	v.add_child(kopf)
	var t := Label.new()
	t.text = T.t("Die Karte des Grossvaters")
	t.add_theme_font_size_override("font_size", 22)
	t.add_theme_color_override("font_color", Color(1, 0.88, 0.6))
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	kopf.add_child(t)
	var h := held()
	if not h.is_empty():
		var hl := Label.new()
		var D1 = load("res://scripts/kit_k1_daten.gd")
		hl.text = T.t("Du spielst: %s (%s)") % [str(h["name"]), T.t(str(D1.ROLLE_NAME.get(str(h["rolle"]), "")))]
		hl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		kopf.add_child(hl)
	var wahl := func(n: int, neu: bool):
		waehler_zu()
		var s := o.duplicate()
		s["kapitel"] = n
		if neu:
			s["held_neu"] = true
		grossvater(s)
	var wo := Stand.weiter_optionen()
	var fertig_k: Array = Stand.stand()["fertig"]
	if not wo.is_empty():                                    # 22.12.2026: go on where one stopped (kit_stand.gd)
		var bw := Button.new()
		bw.name = "weiter"
		bw.text = "▶ " + T.t("Weiterspielen") + " · " + T.t("Kapitel %d") % int(wo["kapitel"])
		bw.custom_minimum_size = Vector2(320, 50)
		UI.primary(bw)
		bw.pressed.connect(func():
			waehler_zu()
			var s := o.duplicate()
			s.merge(wo, true)
			grossvater(s))
		v.add_child(bw)
	var sc := ScrollContainer.new()
	sc.name = "scroll"
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(sc)
	var liste := VBoxContainer.new()
	liste.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	liste.add_theme_constant_override("separation", 10)
	sc.add_child(liste)
	var ganz := Button.new()
	ganz.name = "ganz"
	ganz.text = T.t("Ganzes Spiel ab Kapitel 1")
	ganz.custom_minimum_size = Vector2(320, 50)
	UI.primary(ganz)
	ganz.pressed.connect(func(): wahl.call(int(KAPITEL_FERTIG[0]), false))
	ganz.mouse_filter = Control.MOUSE_FILTER_PASS            # (PASS: a finger on a button scrolls the list too)
	liste.add_child(ganz)
	for n in KAPITEL_FERTIG:
		var D = load("res://scripts/kit_k%d_daten.gd" % int(n))
		var b := Button.new()
		b.name = "kapitel%d" % int(n)
		b.text = ("✓ " if int(n) in fertig_k else "") + T.t("Kapitel %d") % int(n) + " · " + T.t(str(D.TITEL))
		b.custom_minimum_size = Vector2(320, 44)
		var nn := int(n)
		b.pressed.connect(func(): wahl.call(nn, false))
		b.mouse_filter = Control.MOUSE_FILTER_PASS
		liste.add_child(b)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(row)
	if not h.is_empty():
		var bh := Button.new()
		bh.name = "held"
		bh.text = T.t("Held wählen")
		bh.custom_minimum_size = Vector2(150, 40)
		bh.pressed.connect(func(): wahl.call(int(KAPITEL_FERTIG[0]), true))
		row.add_child(bh)
	var bz := Button.new()
	bz.name = "zu"
	bz.text = T.t("Schliessen")
	bz.custom_minimum_size = Vector2(150, 40)
	bz.pressed.connect(func(): waehler_zu())
	row.add_child(bz)
	var place := func():
		if not is_instance_valid(pc) or not pc.is_inside_tree():
			return
		var sz := get_viewport().get_visible_rect().size
		var flach := sz.y < 420.0
		(pc.get_theme_stylebox("panel") as StyleBox).set_content_margin_all(10.0 if flach else 20.0)
		v.add_theme_constant_override("separation", 6 if flach else 10)
		var ziel_n: Node = liste if flach else v
		if kopf.get_parent() != ziel_n:
			kopf.reparent(ziel_n, false)
			ziel_n.move_child(kopf, 0)
		var lm := liste.get_combined_minimum_size()
		sc.custom_minimum_size = Vector2(lm.x + 14.0, 0.0)
		var rest: float = sz.y - 12.0 - pc.get_combined_minimum_size().y   # what the fixed parts leave for the list
		sc.custom_minimum_size.y = clampf(rest, 40.0, lm.y)
		pc.size = Vector2.ZERO
		pc.position = ((sz - pc.get_combined_minimum_size()) * 0.5).max(Vector2.ZERO)
	place.call_deferred()
	var vp := get_viewport()
	vp.size_changed.connect(place)
	_wahl_layer.tree_exiting.connect(func():
		if vp.size_changed.is_connected(place):
			vp.size_changed.disconnect(place))


func waehler_zu() -> void:
	if waehler_offen():
		_wahl_layer.queue_free()
	_wahl_layer = null


func kapitel_weiter() -> void:
	"""the end card: «Weiter» (or its countdown) - the next chapter with the same hero; the backpack (k_rucksack) stays saved"""
	var nx := naechstes_kapitel(kapitel)
	if nx < 0:
		return
	var o := {"kapitel": nx, "rolle": rolle, "name": name_, "kinder": kinder}
	if _touch_force >= 0:
		o["touch"] = _touch_force == 1
	start(o)


func zum_menue() -> void:
	"""the end card: «Zurück zum Menü» - the adventure ends, the menu «Spielen» opens"""
	stop()
	await get_tree().create_timer(0.8).timeout              # (after the scene and the windows of stop())
	if not running and main.get("spielbereich") != null and main.spielbereich.has_method("open"):
		main.spielbereich.open()


func stop() -> void:
	if not running:
		return
	running = false
	phase = ""
	_sag_warte.clear()
	if _stimme_player != null:
		_stimme_player.stream_paused = false
		_stimme_player.stop()
	if figur != null and figur.ok():
		halt.actor = figur.a
		Haltung.zuruecksetzen(halt)
		figur.a.run_top = 0.0
	ansicht = "folge"
	_hw = {}
	for n in _versteckt:
		if is_instance_valid(n):
			n.visible = true
	_versteckt.clear()
	if regie != null:
		regie.zeitlupe_aus()
	Engine.time_scale = 1.0
	if figur != null:
		figur.weg()
	figur = null
	if k3 != null and is_instance_valid(k3):
		k3.aufraeumen()
		k3.queue_free()
	k3 = null
	if land != null and is_instance_valid(land):
		land.abbauen()
	land = null
	if hund != null and is_instance_valid(hund):
		hund._on_schluss()
		hund.queue_free()
	hund = null
	if par != null and is_instance_valid(par):
		par.aufraeumen()
		par.queue_free()
	par = null
	if hud != null and is_instance_valid(hud):
		hud.queue_free()
	hud = null
	_layers_zurueck()
	_ir_kegel_setzen(false)
	ir_an = false
	musik("")
	if main.has_method("set_story_datum"):
		main.set_story_datum(_saved.get("story_datum", {}))   # the real date again (Frei erkunden, scenes)
	if _saved.has("nass") and main.get("colors") != null:
		main.colors.wetness = float(_saved["nass"][0])
		main.colors.puddle = float(_saved["nass"][1])
	if main.has_method("_update_sky"):
		main._update_sky()                                     # the light as before (_licht())
	main.auto_visitors = bool(_saved.get("auto", true))
	main.bt_events = bool(_saved.get("bt_events", true))
	main.weather = str(_saved.get("weather", "clear"))
	main.bt_season = str(_saved.get("bt_season", "auto"))
	main.bt_spot = str(_saved.get("bt_spot", "huette"))
	main.bt_free = _saved.get("bt_free", [])
	main.bt_bed = str(_saved.get("bt_bed", "tent"))
	if _saved.get("bt_wall", null) != null:
		main.bt_wall = _saved["bt_wall"]
	for n in [main.get("rain"), main.get("splashes")]:
		if n != null and is_instance_valid(n):
			(n as Node3D).visible = true
	if _saved.has("tone") and main.env != null:
		var tn: Array = _saved["tone"]
		main.env.tonemap_mode = int(tn[0])
		main.env.tonemap_exposure = float(tn[1])
		main.env.tonemap_white = float(tn[2])
		main.env.glow_intensity = float(tn[3])
	main.set_hour(float(_saved.get("hour", 12.0)))
	main._set_speed(float(_saved.get("speed", 1.0)))
	var sc := str(_saved.get("scene", main.scene))
	if sc != "":
		main.set_scene(sc)


func _layers_aus() -> void:
	for n in get_tree().root.find_children("*", "CanvasLayer", true, false):
		if n == hud or n.is_in_group("k_schicht") or n.is_in_group("spiel_bleibt") or not (n as CanvasLayer).visible:   # (kacheln_fenster.gd: «Hell» of the pause menu)
			continue
		_layers[n] = true
		(n as CanvasLayer).visible = false


func _layers_zurueck() -> void:
	for n in _layers:
		if is_instance_valid(n):
			(n as CanvasLayer).visible = true
	_layers = {}


func touch_an() -> bool:
	if _touch_force >= 0:
		return _touch_force == 1
	return preload("res://scripts/ui_style.gd").finger()


# =======================================================================================================================
# scenes and steps (data of the chapter)
# =======================================================================================================================
func szene_starten(n: int) -> void:
	if karte_an:
		karte_ende(false)
	szene_i = clampi(n, 0, daten.SZENEN.size() - 1)
	if not bool((daten.SZENEN[szene_i] as Dictionary).get("sicht_bleibt", false)):
		sicht_normal(true)                                 # 30.11.: IR / thermal picture never stay into the next scene
	if hud != null:
		hud.karte_bild("")                                 # (a map card of the scene before never stays)
	var sz: Dictionary = daten.SZENEN[szene_i]
	if not _film_stellt_uhr(sz):
		_datum_setzen()                                    # (else together with its new hour: no picture of the night with the summer sun)
	_log("szene:" + str(sz["id"]))
	Stand.szene_merken(self)                               # (kit_stand.gd: «Weiterspielen» comes back to this scene)
	if sz.has("start") and szene_i > 0 and (sz["start"] as Array).size() >= 2:
		var st: Array = sz["start"]
		if figur.pos().distance_to(par.welt(float(st[0]), float(st[1]))) > 8.0:   # only when far away (else: just go on)
			figur_setzen(float(st[0]), float(st[1]))
		if sz.has("blick"):                                # Kapitel 3: facing where it goes on (the axis points the other way)
			var bw: Vector3 = par.welt(float(sz["blick"][0]), float(sz["blick"][1])) - figur.pos()
			figur.a.heading = atan2(-bw.x, -bw.z)
			figur.a.rotation.y = figur.a.heading
		regie.hinter_figur()
	weg = par.weg_punkte(daten.WEGE.get(str(sz["id"]), []))
	schritt_i = -1
	_naechster_schritt()


func _naechster_schritt() -> void:
	if not running:
		return
	var sz: Dictionary = daten.SZENEN[szene_i]
	var L: Array = sz["schritte"]
	schritt_i += 1
	if schritt_i >= L.size():
		if phase == "ende":
			return
		if szene_i + 1 < daten.SZENEN.size() and not bool(daten.SZENEN[szene_i + 1].get("offen", false)):
			szene_starten(szene_i + 1)
		else:
			ziel_text = tx(str(daten.get_script_constant_map().get("ENDE", "Ende von Kapitel 2 – Fortsetzung folgt.")))
			_ziel_p = null
			schritt = {}
		return
	schritt = (L[schritt_i] as Dictionary).duplicate()
	if schritt.has("film"):
		if karte_an:
			karte_ende(false)
		phase = "film"
		_sag_warte.clear()
		figur.geh_zu("film")
		regie.spiele(schritt["film"], func(): _film_fertig())
	elif schritt.has("ziel"):
		schritt["_t0"] = uhr
		_hinweis_i = 0
		abschnitt_angebot = false
		ziel_text = tx(str(schritt["ziel"]))
		_ziel_p = _bis_ort(str(schritt.get("bis", "")))
		schritt["_ueber_i"] = 0
		_ueber_ziel()
		if str(schritt.get("bis", "")) == "aktion:maggie_spalt":
			_maggie_steuern(true)
		if k3 != null:
			k3.schritt_start(schritt)
	elif schritt.has("sag"):
		sag(tx(str(schritt["sag"])), str(schritt.get("wer", "erzaehler")), 0.0, "schritt")
		_naechster_schritt()
	elif schritt.has("musik"):
		musik(str(schritt["musik"]))
		_naechster_schritt()
	elif schritt.has("checkpoint"):
		checkpoint_setzen(str(schritt["checkpoint"]))
		_naechster_schritt()
	elif schritt.has("abzeichen"):
		var w := str(schritt.get("wenn", ""))
		var ok := true
		if w == "funde_alle":
			for f0 in daten.FUNDE_ALLE:
				ok = ok and funde.has(f0)
		elif w == "trocken":
			ok = int(figur.nass) == 0
		elif w.begins_with("nicht:"):
			ok = not merker.has(w.substr(6))
		elif w.begins_with("merker:"):
			ok = merker.has(w.substr(7))
		if ok:
			abzeichen_geben(str(schritt["abzeichen"]))
		_naechster_schritt()
	elif schritt.has("wahl"):                               # Kapitel 1: pack the backpack (3 of 6) - a card, the game waits
		_wahl_zeigen()
	elif schritt.has("maggie"):
		if hund != null and str(schritt["maggie"]) == "riechen":
			hund.riechen(par.welt(float(schritt["s"]), float(schritt["q"])))
		_naechster_schritt()
	else:
		_naechster_schritt()


func _film_fertig() -> void:
	if not running:
		return
	film_move = Vector2.ZERO
	if phase == "film":
		phase = "spiel"
	if figur.zustand == "film":
		figur.geh_zu("haengen" if film_hang else "boden")
	if hund != null and hund.has_meta("sprung_ende"):          # Maggie jumped into the arms: back on her own feet
		hund.remove_meta("sprung_ende")
		hund.setzen_welt(figur.pos() + figur.vorne().cross(Vector3.UP) * 0.8)
	_naechster_schritt()


const PUNKT_H := 1.0                  # m: a goal point lies this high over what one stands on (the ring is at its foot)


func punkt_auf(sv: float, qv: float, ebene_id := "") -> Vector3:
	"""the goal point at [s, q]: PUNKT_H over the surface there (22.12.2026: it was over the natural ground - under the landing
	of the Seeblock, under the attic, in the rock over the ladder, under the hanging bridge)"""
	var w: Vector3 = par.welt(sv, qv)
	return Vector3(w.x, par.oberflaeche(sv, qv, ebene_id) + PUNKT_H, w.z)


func _bis_ort(b: String):
	if b.begins_with("ort_tal:"):
		var pt := b.substr(8).split(",")
		var sqt: Vector2 = par.sq(Vector2(float(pt[0]), float(pt[1])))
		return punkt_auf(sqt.x, sqt.y)
	if b.begins_with("ort:"):
		var p := b.substr(4).split(",")
		return punkt_auf(float(p[0]), float(p[1]))
	if b.begins_with("fund:"):
		var id := b.substr(5)
		if par.dinge.has(id):
			var c: Vector2 = par.sq(par.dinge[id]["c"])
			var z: Vector3 = punkt_auf(c.x, c.y)
			var auf: float = par.top_welt(id) + PUNKT_H    # the thing lies on another level (the tin on the attic): there -
			if absf(z.y - auf) > 1.5:                      # in a box or a crack at arm's height: the ring stays on the ground
				z.y = auf
			return z
	if b.begins_with("aktion:"):
		var ak: Dictionary = par.aktion(b.substr(7))
		if not ak.is_empty():
			var p2: Vector2 = par.sq(ak["p"])
			if (ak["d"] as Dictionary).has("punkt"):       # (the middle of a thick tree: the point lies in front of it)
				p2 = Vector2(float(ak["d"]["punkt"][0]), float(ak["d"]["punkt"][1]))
			return punkt_auf(p2.x, p2.y, str(ak["d"].get("ebene", "")))
	return null


func _auf_hoehe(zp) -> bool:
	"""an «ort» goal on a ledge counts only up there, not at the foot of the wall below it (21.11.: «Klettere … hoch» was done
	at the bottom)"""
	if not (zp is Vector3):
		return true
	return absf(figur.pos().y - float(main.ground_y(zp.x, zp.z))) < float(schritt.get("hoehe_tol", 1.0))   # (a goal on a steep slope: more, Kapitel 6)


func _ueber_ziel() -> void:
	"""a step with «ueber» [[s, q, r], …]: the compass and the marker lead over these points first (the bridge head)"""
	var U: Array = schritt.get("ueber", [])
	var i := int(schritt.get("_ueber_i", 0))
	if i < U.size():
		_ziel_p = punkt_auf(float(U[i][0]), float(U[i][1]))
	else:
		_ziel_p = _bis_ort(str(schritt.get("bis", "")))
		if _ziel_p == null:
			_ziel_p = _ziel_ersatz()


func _ziel_ersatz():
	"""a step whose goal has no place of its own (22.12.2026: no marker, an empty compass): «punkt» [s, q] = where it is done
	(the foot of the ladder), «naechstes» ["fund:…" / "aktion:…", …] = the nearest of these that is still open (the logs,
	the marks on the rock)"""
	if schritt.has("naechstes") and figur != null and figur.ok():
		var best = null
		var bd := 1.0e9
		for b in schritt["naechstes"]:
			var bs := str(b)
			var id := bs.substr(bs.find(":") + 1)
			if (bs.begins_with("fund:") and funde.has(id)) or (bs.begins_with("aktion:") and erledigt.has(id)):
				continue
			var p = _bis_ort(bs)
			if p is Vector3 and figur.pos().distance_to(p) < bd:
				bd = figur.pos().distance_to(p)
				best = p
		if best != null:
			return best
	if schritt.has("punkt"):
		var pk: Array = schritt["punkt"]
		return punkt_auf(float(pk[0]), float(pk[1]))
	return null


func _ueber_da(u: Array) -> bool:
	"""is the figure at this point of the way: within its radius - and, with a 4th value, about as high as the ground there
	(Kapitel 6: a ledge up a wall counts on the ledge, not on the floor below it)"""
	var mp: Vector2 = par.sq_von(figur.pos())
	if mp.distance_to(Vector2(float(u[0]), float(u[1]))) >= float(u[2]):
		return false
	if u.size() > 3:
		var w: Vector3 = par.welt(float(u[0]), float(u[1]))
		return absf(figur.pos().y - float(main.ground_y(w.x, w.z))) < float(u[3])
	return true


const STECKEN_S := 90.0               # s without progress in one step: «Zum nächsten Abschnitt springen» in the pause menu
const STECKEN_MAX := 180.0            # nobody waits longer for the way out
var abschnitt_angebot := false
var test_frei := false                # tests (kit_weg_test.gd): no steps, only walking


func stecken_s() -> float:
	"""«Hängst du fest?» nach so vielen Sekunden ohne Fortschritt: STECKEN_S, für lange Schritte ihr Feld «fest_s» (höchstens STECKEN_MAX)"""
	return clampf(float(schritt.get("fest_s", STECKEN_S)), STECKEN_S, STECKEN_MAX)


func _schritt_tick() -> void:
	if test_frei or schritt.is_empty() or not schritt.has("ziel") or phase != "spiel":
		return
	if str(schritt["ziel"]).contains("{sitz_taste}") and str(schritt.get("_geraet", "")) != geraet():
		schritt["_geraet"] = geraet()                      # the goal line names the button of the device in use
		ziel_text = tx(str(schritt["ziel"]))
	var U: Array = schritt.get("ueber", [])
	var ui := int(schritt.get("_ueber_i", 0))
	if ui < U.size():
		var neu_i := -1
		for j in range(U.size() - 1, ui - 1, -1):           # (a point further on counts too: nobody has to go back for one)
			if _ueber_da(U[j]):
				neu_i = j + 1
				break
		if neu_i > ui:
			schritt["_ueber_i"] = neu_i
			schritt["_t0"] = uhr                          # progress: the hints and the offer start again
			_hinweis_i = 0
			_marker_t = 0.6
			_ueber_ziel()
	elif schritt.has("naechstes"):
		_ziel_p = _ziel_ersatz()                           # the nearest log / mark still open
	if not abschnitt_angebot and uhr - float(schritt.get("_t0", uhr)) > stecken_s():
		abschnitt_angebot = true
		_marker_t = 3.0
		sag(tx("Hängst du fest? Der leuchtende Punkt zeigt den Weg – oder im Pausenmenü: «Zum nächsten Abschnitt springen»."), "blinki", 0.0, "schritt")   # (the offer at once, his line after the voice)
	var b := str(schritt.get("bis", ""))
	var fertig := false
	if b.begins_with("ort:"):
		var p := b.substr(4).split(",")
		var me: Vector2 = par.sq_von(figur.pos())
		fertig = me.distance_to(Vector2(float(p[0]), float(p[1]))) < float(p[2]) and figur.zustand == "boden" and _auf_hoehe(_bis_ort(b))
	elif b.begins_with("ort_tal:"):
		var pt := b.substr(8).split(",")
		var me2: Vector2 = par.tal_von(figur.pos())
		fertig = me2.distance_to(Vector2(float(pt[0]), float(pt[1]))) < float(pt[2]) and figur.zustand == "boden" and _auf_hoehe(_bis_ort(b))
	elif b.begins_with("aktion:"):
		fertig = erledigt.has(b.substr(7))
	elif b.begins_with("fund:"):
		fertig = funde.has(b.substr(5))
	elif b.begins_with("zeit:"):
		fertig = uhr > float(schritt.get("_t0", uhr)) + float(b.substr(5))
	_hinweise_tick()
	if schritt.has("merke_halt") and par.ding_bei(figur.pos()) == str(schritt["merke_halt"]):   # stopping on the bridge
		if float(figur.a.cur_speed) < 0.3:
			_halt_t += get_process_delta_time()
			if _halt_t > 0.6:
				merke(str(schritt["merke_halt"]) + "_halt")
		else:
			_halt_t = 0.0
	if fertig:
		_naechster_schritt()


func ziel_welt():
	if steuer_maggie and not maggie_gesteuert:
		return maggie_ziel()
	if k3 != null and k3.ziel() != null:
		return k3.ziel()
	return _ziel_p


func maggie_ziel():
	"""while steering Maggie: first the window in the wall, then the bolt (the compass and the marker follow)"""
	if k3 != null and k3.has_method("maggie_ziel"):
		return k3.maggie_ziel()                             # Kapitel 5: the chapter steers her itself
	var ak: Dictionary = par.aktion("maggie_spalt")
	if ak.is_empty() or hund == null:
		return _ziel_p
	var d: Dictionary = ak["d"]
	var hp: Vector3 = hund.ppos(hund.hund)
	var hs: Vector2 = par.sq(Vector2(hp.x, hp.z))
	if hs.x < float(d.get("hinter_wand", 37.5)) and d.has("fenster"):
		var f: Array = d["fenster"]
		return par.welt(float(f[0]), float(f[1]), float(f[2]))
	var z: Array = d["ziel"]
	return par.welt(float(z[0]), float(z[1]), 1.2)


const HINWEIS_STD := [[30.0, "Schau auf den Kompass: die gelbe Marke zeigt zum Ziel.", "blinki"], [55.0, "Folge dem leuchtenden Punkt.", "blinki"]]


func _hinweise_tick() -> void:
	"""a hint after some time without progress in a step: the step's own («hinweise» [[s, text, who]]), else two general ones"""
	if schritt.is_empty() or not schritt.has("ziel") or phase != "spiel":
		return
	var L: Array = schritt.get("hinweise", HINWEIS_STD)
	if _hinweis_i >= L.size():
		return
	var h: Array = L[_hinweis_i]
	if uhr - float(schritt.get("_t0", uhr)) > float(h[0]) and stimme_rest() <= 0.0:     # (a hint waits until the voice has finished)
		_hinweis_i += 1
		sag(tx(str(h[1])), str(h[2]) if h.size() > 2 else "blinki")
		if _marker != null:
			_marker_t = 2.5                                      # the marker pulses stronger for a moment


func marker_fuss(p: Vector3) -> Vector3:
	"""where the ring of the marker lies for the goal point p (p itself = no ring, a dot in the air: Maggie's window in the wall)"""
	if not steuer_maggie or maggie_gesteuert:
		return p - Vector3(0, PUNKT_H - 0.05, 0)
	var g: float = main.ground_y(p.x, p.z)                       # steering Maggie: her goals lie 0.3 … 1.2 m over the ground
	return Vector3(p.x, g + 0.05, p.z) if p.y - g > -0.2 and p.y - g < 1.4 else p


# ---- the marker at the current target: a ring on the ground and a soft beam of light, pulsing --------------------------------
func _marker_tick(real_dt: float) -> void:
	var zp = ziel_welt() if phase == "spiel" else null
	if k3 != null and k3.has_method("kein_marker") and k3.kein_marker():
		zp = null                                          # Kapitel 4: on the bearing only the compass
	if not (zp is Vector3):
		if _marker != null:
			_marker.visible = false
		return
	if _marker == null:
		_marker = Node3D.new()
		_marker.name = "kit_marker"
		add_child(_marker)
		var gm := StandardMaterial3D.new()
		gm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		gm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		gm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		gm.albedo_color = Color(1.0, 0.78, 0.3, 0.55)
		gm.cull_mode = BaseMaterial3D.CULL_DISABLED
		var ring := MeshInstance3D.new()
		var tm := TorusMesh.new()
		tm.inner_radius = 0.42
		tm.outer_radius = 0.55
		tm.rings = 24
		tm.ring_segments = 6
		ring.mesh = tm
		ring.scale = Vector3(1, 0.2, 1)
		ring.material_override = gm
		ring.name = "ring"
		_marker.add_child(ring)
		var beam := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.02
		cm.bottom_radius = 0.16
		cm.height = 3.0
		cm.radial_segments = 8
		cm.cap_top = false
		cm.cap_bottom = false
		beam.mesh = cm
		beam.position = Vector3(0, 1.5, 0)
		var bm := gm.duplicate() as StandardMaterial3D
		bm.albedo_color = Color(1.0, 0.8, 0.35, 0.22)
		beam.material_override = bm
		beam.name = "beam"
		_marker.add_child(beam)
		var dot := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.12
		sm.height = 0.24
		dot.mesh = sm
		dot.material_override = gm
		dot.name = "dot"
		_marker.add_child(dot)
	_marker.visible = true
	var p: Vector3 = zp
	var fuss := marker_fuss(p)
	var auf_boden := fuss != p                                   # ring and beam on every goal one walks to (22.12.2026: a place,
	_marker.global_position = fuss                               # an action, a find) - only the window for Maggie is a dot
	(_marker.get_node("ring") as Node3D).visible = auf_boden
	(_marker.get_node("beam") as Node3D).visible = auf_boden
	(_marker.get_node("dot") as Node3D).visible = not auf_boden
	_marker_t = maxf(0.0, _marker_t - real_dt)
	var puls := 1.0 + 0.18 * sin(uhr * 4.0) + 0.5 * _marker_t
	_marker.scale = Vector3.ONE * puls
	var near: bool = figur.pos().distance_to(p) < 1.6 and not steuer_maggie
	_marker.visible = not near


func nord_off() -> float:
	return float(bt.tal.rotation.y) if bt != null else 0.0


func tal_dir_welt(v: Vector2) -> Vector2:
	var w: Vector3 = bt.tal.transform.basis * Vector3(v.x, 0, v.y)
	return Vector2(w.x, w.z)


func checkpoint_setzen(id: String) -> void:
	var cp = daten.CHECKPOINTS.get(id, null)
	if cp == null:
		return
	checkpoint_id = id
	if cp is Dictionary:
		checkpoint = par.W(par.G(float(cp["tal"][0]), float(cp["tal"][1])))
	else:
		checkpoint = par.welt(float(cp[0]), float(cp[1]))
	_log("checkpoint:" + id)


func zurueck_zum_checkpoint() -> void:
	hud.blende(1.1)
	var cp: Vector3 = checkpoint
	get_tree().create_timer(0.5, true, false, true).timeout.connect(func():
		if not running or figur == null:
			return
		film_hang = false
		figur.setzen(cp, par.yaw_achse())
		figur.geh_zu("boden")
		sicht_normal()                                     # (back at the checkpoint: the normal picture)
		if hund != null and hund.modus in ["folgen", "warten"]:
			hund.setzen_welt(cp + Vector3(1.0, 0, 1.0))
		regie.hinter_figur()
		musik("explore"))


# =======================================================================================================================
# every frame
# =======================================================================================================================
func _process(dt: float) -> void:
	if not running or phase == "laden" or figur == null or not figur.ok():
		return
	if main.scene != "bergtal":
		stop()
		return
	uhr += dt
	_fps_t += get_process_delta_time() / maxf(Engine.time_scale, 0.01)
	if _fps_t >= 1.0:
		_fps_t = 0.0
		fps_log.append(Engine.get_frames_per_second())
		if fps_log.size() > 30:
			fps_log.pop_front()
	var ein := eingabe(dt)
	set_meta("_roh_sprung", phase == "film" and (bool(ein.get("sprung", false)) or bool(ein.get("aktion", false))))
	if phase in ["pause", "ende"]:
		ein = {}
		if main.padmap != null:
			main.padmap.karten_tick(hud._menu if phase == "pause" else hud._ende, main.padmap.devices(), func():
				if phase == "pause" and not hud.zurueck():                # B in the book or on a page: back to the pause menu first (25.12.2026)
					pause(false))
	elif hud != null and hud.wahl_offen() and main.padmap != null:      # Nr. sim-56: eine Entscheidung im Kapitel auch mit dem Controller
		main.padmap.karten_tick(hud._wahl_panel, main.padmap.devices(), Callable())
		if eingabe_geraet == "pad":                          # A wählt in der Karte und springt dabei nicht; «Aktion» bleibt frei wie bisher
			ein["sprung"] = false
	if k3 != null and phase != "pause":                      # Pause: Rätsel lesen die Tastatur selbst (Esc / Enter am Schloss) - alles ruht
		ein = k3.tick(dt, ein)
	if _wechsel_wunsch:
		_wechsel_wunsch = false
		maggie_wechsel(not maggie_gesteuert)
	if _ruf_bis > 0.0 and not maggie_gesteuert:            # Maggie gerufen: umschalten, sobald sie nah ist
		if uhr > _ruf_bis or maggie_sperre() != "":
			var zu_lang := uhr > _ruf_bis
			_ruf_bis = 0.0
			if zu_lang:
				hud.toast(T.t("Maggie kommt nicht durch – geh näher zu ihr"), 3.0)
		elif maggie_abstand() <= MAGGIE_NAH:
			_ruf_bis = 0.0
			maggie_wechsel(true)
	if maggie_gesteuert:
		var gr := maggie_sperre()
		if gr != "" or not steuer_maggie:
			maggie_wechsel(false, true)
			if gr != "":
				hud.toast(T.t("Zurück zur Figur") + " · " + T.t(gr), 3.0)
	if steuer_maggie and maggie_gesteuert and hund != null:
		hund.steuern_frei(ein.get("mv", Vector2.ZERO), bool(ein.get("run", false)), dt)
		ein = _figur_folgt(ein)
	elif steuer_maggie and hund != null:
		if _maggie_auto:
			if hund.zustand_hund != "aktion":
				_maggie_ziel_pruefen(true)
		else:
			var mv: Vector2 = ein.get("mv", Vector2.ZERO)
			if hund.modus != "getragen" and hund.zustand_hund != "aktion":   # (Kapitel 6: a jump, a fetch of her own)
				hund.steuern(mv, dt)
			_maggie_ziel_pruefen(bool(ein.get("aktion", false)))
		ein = k3.figur_beim_hund(dt) if k3 != null and k3.has_method("figur_beim_hund") else {}   # Kapitel 6: the figure follows
	_personen_tick(dt)
	if not qte.is_empty():
		if bool(ein.get("sprung", false)) or bool(ein.get("aktion", false)) or bool(get_meta("_roh_sprung", false)):
			merke(str(qte["id"]))
			figur.a.aktion("heben", 1.4)
			hud.toast(tx("Gefangen!"), 2.0)
			qte = {}
		elif uhr > float(qte["bis"]):
			qte = {}
	if karte_an:
		_karte_tick(dt, ein)
		ein = {"look": ein.get("look", Vector2.ZERO), "zoom": ein.get("zoom", 0.0)}
	if bool(ein.get("foto", false)):
		foto()
	if _figur_zug is Vector3:
		var to: Vector3 = _figur_zug - figur.pos()
		to.y = 0.0
		film_move = Vector2(to.x, to.z).normalized() * (1.0 if film_run else 0.7) if to.length() > 0.4 else Vector2.ZERO
		if to.length() <= 0.4:
			_figur_zug = null
			regie.zug_fertig("figur")
	if _haltung_frame(ein):
		figur.a.puppet = false                                # swimming at the surface (figur_haltung.gd)
		figur.a.frozen = false
		figur.a.ctl_move = ein.get("mv", Vector2.ZERO)
		figur.a.ctl_run = false
	else:
		figur.vor(dt, ein)
	set_meta("_ein", ein)
	if hud.touch != touch_an():
		hud.set_touch(touch_an())
	if _sub_bis > 0.0 and uhr > _sub_bis:
		_sub_bis = 0.0
		hud.untertitel("", "", Color.WHITE)
	if not _sag_warte.is_empty() and phase == "spiel" and stimme_rest() <= 0.0:
		var sw: Array = _sag_warte.pop_front()
		if uhr < float(sw[2]):
			sag(str(sw[0]), str(sw[1]), 0.0, "schritt")


func spaet(dt: float, real_dt: float) -> void:
	"""after the actors (kit_spaet.gd): height, walls, actions, the camera, the HUD"""
	if not running or phase == "laden" or figur == null or not figur.ok():
		return
	var ein: Dictionary = get_meta("_ein", {})
	if par.bruecke != null:
		par.bruecke.tick(self, dt)
	if not _wasser_frame():
		figur.nach(dt, ein)
	if not nach_klettern.is_empty() and figur.zustand == "boden":
		var alt := nach_klettern
		nach_klettern = {}
		if alt.has("d"):
			figur._balance_start(alt["d"])
	_ebene_tick()
	_lampe_tick()
	_dach_tick()
	_schritt_tick()
	_marker_tick(real_dt)
	_licht()
	regie.tick(dt, real_dt, ein)
	_ansicht_tick(dt)
	hud.tick(real_dt)


# ---- input ------------------------------------------------------------------------------------------------------------------
var _k_alt := {}


func _taste(k: int) -> bool:
	return Input.is_key_pressed(k)


func _neu(key: String, on: bool) -> bool:
	var was := bool(_k_alt.get(key, false))
	_k_alt[key] = on
	return on and not was


func eingabe(dt: float) -> Dictionary:
	"""keyboard + game controller + touch → one wish; mv is in WORLD x/z, relative to the camera"""
	var f := 0.0
	var r := 0.0
	var run := false
	var sp := false
	var sp_h := false
	var akt := false
	var look := Vector2.ZERO
	var zoom := 0.0
	if not main.typing():
		if _taste(KEY_W) or _taste(KEY_UP):
			f += 1.0
		if _taste(KEY_S) or _taste(KEY_DOWN):
			f -= 1.0
		if _taste(KEY_D) or _taste(KEY_RIGHT):
			r += 1.0
		if _taste(KEY_A) or _taste(KEY_LEFT):
			r -= 1.0
		run = _taste(KEY_SHIFT)
		sp_h = _taste(KEY_SPACE)
		sp = _neu("space", sp_h)
		akt = _neu("e", _taste(KEY_E) or _taste(KEY_F))
		if f != 0.0 or r != 0.0 or sp_h or akt:
			eingabe_geraet = "tasten"
		var wk := _wechsel_taste()
		if wk != 0 and _neu("wechsel", _taste(wk)):
			_wechsel_wunsch = true                             # 29.11.2026: Person ⇄ Maggie (Belegung von «Frei erkunden», Standard H)
		for kw in [["c", KEY_C, "haltung"], ["x", KEY_X, "sitzen"], ["z", KEY_Z, "liegen"], ["v", KEY_V, "ansicht"]]:
			if _neu(str(kw[0]), _taste(int(kw[1]))):
				_hw[str(kw[2])] = true                          # like «Frei erkunden»: C posture, X sit, Z lie, V view
		_foto_wunsch = _foto_wunsch or _neu("p", _taste(KEY_P))
		if _neu("n", _taste(KEY_N)) and sicht_an():
			sicht_normal(true)                                 # 30.11.: N = normal picture (IR light / thermal picture off), always
	var k := Vector2(f, r)
	var pm = main.get("padmap")
	if pm != null:
		var ls: Vector2 = pm.stick_clean(1 if main.pad_swap else 0)
		var rs: Vector2 = pm.stick_clean(0 if main.pad_swap else 1)
		if ls.length() > 0.0:
			k += Vector2(-ls.y, ls.x)
			run = run or ls.length() > 0.97
		if rs.length() > 0.0:
			look += Vector2(rs.x * 2.4, pm.blick_y(rs.y) * 1.3) * dt
		var p5 := pad_ps5()
		if p5:                                                 # PS5-Standard (29.11.2026, 18:10): L3 sprinten (an bis zum Anhalten),
			if pm.hit("l3"):                                   # ✕ springen, □ Aktion, ○ ducken, R2 Foto, △ Maggie (Belegung)
				_sprint = not _sprint
			if ls.length() < 0.15 and k.length() < 0.15:
				_sprint = false
			run = run or _sprint
			akt = akt or pm.hit("x")
			if pm.hit("b"):
				_hw["haltung"] = true
			if pm.trig("r2") > 0.5 and not bool(_k_alt.get("r2", false)):
				_foto_wunsch = true
			_k_alt["r2"] = pm.trig("r2") > 0.5
		else:
			run = run or pm.trig("r2") > 0.5
			akt = akt or pm.hit("x") or pm.hit("b")
		if ls.length() > 0.0 or rs.length() > 0.0 or pm.btn("a") or pm.btn("x") or pm.btn("b"):
			eingabe_geraet = "pad"
		sp_h = sp_h or pm.btn("a")
		sp = sp or pm.hit("a")
		for kw in [["down", "haltung"], ["left", "sitzen"], ["right", "liegen"], ["r3", "ansicht"]]:
			if pm.hit(str(kw[0])):
				_hw[str(kw[1])] = true                          # ✚ ↓ posture, ✚ ← sit, ✚ → lie, R3 view
		if pm.hit("start"):
			_pause_druck()
		if _neu("wechsel_pad", _wechsel_pad(pm)):
			_wechsel_wunsch = true                             # (Standard: L3)
	if hud != null:
		var tc: Dictionary = hud.nimm_touch()
		var sv: Vector2 = tc["mv"]
		if sv.length() > 0.08:
			k += Vector2(-sv.y, sv.x)
			run = run or sv.length() > 0.96
		look += (tc["look"] as Vector2) * Vector2(0.006, 0.004)
		sp = sp or bool(tc["sprung"])
		sp_h = sp_h or bool(tc["sprung_h"])
		akt = akt or bool(tc["aktion"])
		if bool(tc.get("haltung", false)):
			_hw["haltung"] = true
		if bool(tc.get("maggie", false)):
			_wechsel_wunsch = true
	look += _maus_look
	_maus_look = Vector2.ZERO
	zoom = _zoom
	_zoom = 0.0
	if not _test.is_empty():
		if uhr < float(_test["bis"]) or not bool(_test.get("_used", false)):
			_test["_used"] = true                         # (at least one frame, even when a frame is longer than the wish)
			var te: Dictionary = _test["ein"]
			if te.has("mv"):
				k = Vector2(float(te["mv"][0]), float(te["mv"][1]))
			run = bool(te.get("run", run))
			if bool(te.get("sprung", false)) and not bool(_test.get("_sp", false)):
				sp = true
				_test["_sp"] = true
			if bool(te.get("aktion", false)) and not bool(_test.get("_ak", false)):
				akt = true
				_test["_ak"] = true
			sp_h = sp_h or bool(te.get("halten", false))
		else:
			_test = {}
	k = k.limit_length(1.0)
	var cb: Basis = regie.lauf_basis() if regie != null else main.view_cam.global_transform.basis   # (Ausblick: the direction stays)
	var fw := -cb.z
	if absf(fw.y) > 0.97:
		fw = cb.y                      # the view from above: «up» on the screen is forward
	fw.y = 0.0
	fw = fw.normalized() if fw.length() > 0.01 else Vector3(0, 0, -1)
	var rt := fw.cross(Vector3.UP).normalized()
	var mv3 := fw * k.x + rt * k.y
	if not _test.is_empty() and (_test["ein"] as Dictionary).has("ziel") and figur != null and figur.ok():
		var zw: Array = _test["ein"]["ziel"]                # tests (kit_weg_test.gd): straight to a world point
		var to := Vector3(float(zw[0]), 0, float(zw[1])) - Vector3(figur.pos().x, 0, figur.pos().z)
		mv3 = to.normalized() if to.length() > 0.05 else Vector3.ZERO
	var quer := 0.0
	if figur != null and figur.ok() and figur.zustand == "balance":
		var right_f: Vector3 = figur.vorne().cross(Vector3.UP).normalized()
		quer = mv3.dot(right_f)
	var fo := _foto_wunsch
	_foto_wunsch = false
	if hud != null and hud.tap_foto:
		fo = true
		hud.tap_foto = false
	return {"foto": fo, "mv": Vector2(mv3.x, mv3.z), "run": run, "sprung": sp, "sprung_h": sp_h, "aktion": akt, "vor": k.x,
		"quer": quer, "look": look, "zoom": zoom}


# ---- the movements of «Frei erkunden» (22.11.2026): posture, sitting, lying, wading, swimming, the views ---------------------
class HaltWirt:
	"""what figur_haltung.gd works on (the kit has a function «wasser»)"""
	var main
	var actor
	var figur
	var haltung := "stehen"
	var wasser := ""
	var spiegel := 0.0
	var sitz := {}


var halt := HaltWirt.new()
var _hw := {}                           # the wishes since the last frame: haltung | sitzen | liegen | ansicht
var ansicht := "folge"                  # folge (behind) | augen (own eyes) | oben (from above) - V, like «Frei erkunden»
const ANSICHTEN := ["folge", "augen", "oben"]


func haltung_frei() -> bool:
	"""postures everywhere in the game - not in a film, while climbing / hanging / balancing (zustand), steering Maggie,
	on the map, or where the chapter needs its own action (k3.haltung_erlaubt(): the raft)"""
	if phase != "spiel" or figur == null or not figur.ok() or str(figur.zustand) != "boden":
		return false
	if steuer_maggie or karte_an or _figur_zug is Vector3:
		return false
	if k3 != null and k3.has_method("haltung_erlaubt") and not k3.haltung_erlaubt():
		return false
	return true


func _haltung_frame(ein: Dictionary) -> bool:
	"""before the actors: the wishes, what actor.gd does with the posture; true = the figure swims (no kit_figur steps)"""
	var hw := _hw
	_hw = {}
	if bool(hw.get("ansicht", false)) and phase == "spiel":
		ansicht = ANSICHTEN[(ANSICHTEN.find(ansicht) + 1) % ANSICHTEN.size()]
		if ansicht == "folge":
			regie.hinter_figur()
	if figur == null or not figur.ok() or phase == "pause":
		return false
	halt.main = main
	halt.actor = figur.a
	halt.figur = figur
	if not haltung_frei():
		if halt.haltung != "stehen" or halt.wasser != "":
			var lag := halt.haltung in ["sitzen", "liegen"]
			Haltung.zuruecksetzen(halt)                      # a film, a climb, the raft: standing (and dry) again
			if lag and str(figur.zustand) == "boden":
				figur.a.frozen = false
		return false
	# the fast run of «Frei erkunden» (developer switch ex_schnell, step ex_ptempo) - never slower than the normal run: the
	# jumps of the chapters are made for it
	Haltung.tick(halt, ein, hw, 1.0, true, maxf(ExPerson.renn_tempo(main), ExPerson.V_RENNEN))
	Haltung.sprung_filter(halt, ein)
	return halt.wasser == "schwimmen"


func _wasser_frame() -> bool:
	"""after the actors: deep water of the world = swimming; the water of a puzzle (parcours «wasser»: the stream, the lake
	of the raft) stays what it is - back to the last point (kit_figur.gd), so swimming never skips a gate"""
	if not haltung_frei():
		return false
	var gf: Dictionary = par.gefahr_bei(figur.a.position) if par != null else {}
	if not gf.is_empty() and str(gf.get("art", "")) == "wasser":
		if halt.wasser == "schwimmen":
			halt.wasser = ""
			figur.y = main.ground_y(figur.a.position.x, figur.a.position.z)
			figur.geh_zu("boden")
		return false
	var wa: Dictionary = Welt.wasser(main, figur.a.position)
	if halt.wasser != "schwimmen" and (wa.is_empty() or float(figur.y) > float(wa["spiegel"]) + 0.12):
		halt.wasser = ""                                     # dry - also on a stone, a bridge or a block above the water
		return false
	return Haltung.wasser_tick(halt, func(n): ton(n))


func kopf_hoehe() -> float:
	"""kit_regie.gd: where the follow camera looks (the head) - lower when crouching, crawling, sitting, lying, swimming"""
	if halt.wasser == "schwimmen":
		return 0.45
	return {"stehen": 1.45, "geduckt": 1.0, "kriechen": 0.55, "sitzen": 1.0, "liegen": 0.4}.get(halt.haltung, 1.45)


var _eye_p := Vector3.ZERO


func _ansicht_tick(dt: float) -> void:
	"""V: the own eyes or from above (only in the game; films and fixed shots keep their camera)"""
	if ansicht == "folge" or phase != "spiel" or regie.film_an or regie.art != "folge" or not figur.ok():
		return
	var cam: Camera3D = main.view_cam
	var yw := float(regie.yaw)
	var fw := Vector3(-sin(yw), 0, -cos(yw))
	if ansicht == "augen":
		var want: Vector3 = figur.pos() + Vector3(0, Haltung.augen_hoehe(halt.haltung) if halt.wasser != "schwimmen" else 0.35, 0) + fw * 0.15
		_eye_p = want if _eye_p.distance_to(want) > 2.0 else _eye_p.lerp(want, clampf(dt * 14.0, 0.0, 1.0))
		cam.fov = 70.0
		cam.near = 0.05
		cam.global_position = _eye_p
		cam.look_at(_eye_p + fw * 10.0 + Vector3(0, -1.2 + (0.38 - float(regie.pitch)) * 4.0, 0), Vector3.UP)
	else:
		var tp: Vector3 = figur.pos() + Vector3(0, 0.8, 0)
		cam.fov = 70.0
		cam.global_position = tp + Vector3(0.01, float(regie.dist) * 2.6 + 6.0, 0.01)
		cam.look_at(tp, fw)


var _maus_look := Vector2.ZERO
var _foto_wunsch := false
var _zoom := 0.0


func _input(ev: InputEvent) -> void:
	if not running or phase == "laden":
		return
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var kc: int = (ev as InputEventKey).keycode
		if kc == KEY_ESCAPE:
			if phase == "film":
				ueberspringen()
			else:
				_pause_druck()
			get_viewport().set_input_as_handled()
			return
		if phase == "film" and kc in [KEY_SPACE, KEY_ENTER]:
			ueberspringen()
			get_viewport().set_input_as_handled()
			return
	if ev is InputEventKey and phase != "pause" and not main.typing():
		get_viewport().set_input_as_handled()            # W A S D, Space, E … belong to the game (not the fly view)


func _unhandled_input(ev: InputEvent) -> void:
	if not running or phase in ["laden", "pause"]:
		return
	if ev is InputEventMouseMotion and (ev.button_mask & (MOUSE_BUTTON_MASK_LEFT | MOUSE_BUTTON_MASK_RIGHT)) != 0 and not (hud != null and hud.touch):
		_maus_look += Vector2(ev.relative.x * 0.006, ev.relative.y * 0.004)
		get_viewport().set_input_as_handled()
	elif ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP:
			_zoom -= 0.5
		elif ev.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			_zoom += 0.5
		get_viewport().set_input_as_handled()


func _pause_druck() -> void:
	pause(phase != "pause")


func pause(on: bool) -> void:
	if not running:
		return
	if on and phase != "pause":
		_pause_vor = phase
		phase = "pause"
		regie.zeitlupe_aus()
		hud.menu(true)
		if _stimme_player != null:
			_stimme_player.stream_paused = true
	elif not on and phase == "pause":
		if _stimme_player != null:
			_stimme_player.stream_paused = false
		phase = _pause_vor if _pause_vor != "" else "spiel"
		hud.menu(false)


func ueberspringen() -> void:
	if _stimme_player != null:
		_stimme_player.stop()
	if phase == "film":
		regie.ueberspringen()


func abschnitt_springen() -> void:
	"""the way out when stuck (pause menu after STECKEN_S): the goal of this step counts as reached"""
	pause(false)
	if schritt.is_empty() or not schritt.has("ziel"):
		return
	var b := str(schritt.get("bis", ""))
	_log("abschnitt_springen:" + b)
	hud.blende(1.0)
	if b.begins_with("ort:"):
		var p := b.substr(4).split(",")
		figur_setzen(float(p[0]), float(p[1]))
		figur.geh_zu("boden")
	elif b.begins_with("ort_tal:"):
		var pt := b.substr(8).split(",")
		figur.setzen(par.W(par.G(float(pt[0]), float(pt[1]))))
		figur.geh_zu("boden")
	elif b.begins_with("aktion:"):
		var id := b.substr(7)
		if steuer_maggie and id != "maggie_spalt":
			_maggie_steuern(false)
		if id == "maggie_spalt":
			_maggie_auto = false
			_maggie_steuern(false)
		if id == "karte" and karte_an:
			karte_ende(true)
		if schritt.has("sprung"):                              # the ladder of Kapitel 1 (22.12.2026): up on the attic, not only ticked off
			var sp: Dictionary = schritt["sprung"]
			_ebene(str(sp.get("ebene", "")), true)
			var so: Array = sp["ort"]
			figur.setzen(par.welt(float(so[0]), float(so[1])), par.yaw_achse())
			figur.geh_zu("boden")
			if hund != null:                                   # (Maggie beside the figure, up there)
				hund.setzen_welt(figur.pos() + figur.vorne().cross(Vector3.UP) * 0.7)
		if k3 == null or not k3.has_method("abschnitt_fertig") or not k3.abschnitt_fertig(id):   # a puzzle of the chapter: solved
			aktion_fertig(id)                                      # (22.12.2026: the lock, the wall, the sketch took «done» back)
	elif b.begins_with("fund:"):
		var fid := b.substr(5)
		if par.dinge.has(fid) and bool(par.dinge[fid]["d"].get("nur_ir", false)) and not ir_an:
			ir_umschalten()
		fund(fid)
	abschnitt_angebot = false
	regie.hinter_figur()


func kinder_umschalten() -> void:
	kinder = not kinder
	figur.kinder = kinder
	hud.toast(T.t("Kindermodus an") if kinder else T.t("Kindermodus aus"))


# =======================================================================================================================
# what the parts call
# =======================================================================================================================
func sag(text: String, wer: String, d := 0.0, art := "") -> void:
	"""one line: subtitle and voice. art: "film" (kit_regie.gd: the film waits for the voice) | "schritt" (a line of the story: waits
	until the voice before it has finished) | "" (a reaction, a hint: at once; Blinki never cuts a line of the story off - then
	only his subtitle comes)"""
	if hud == null:
		return
	if art == "schritt" and text != "" and stimme_rest() > 0.0:
		_sag_warte.append([text, wer, uhr + 15.0])
		return
	if text == "":
		hud.untertitel("", "", Color.WHITE)
		_sub_bis = 0.0
		if _stimme_player != null:
			_stimme_player.stop()
		return
	var sp: Array = daten.SPRECHER.get(wer, ["", Color.WHITE])
	var nm := tx(str(sp[0])) if str(sp[0]) != "" else ""
	hud.untertitel(text, nm, sp[1])
	_sub_bis = uhr + (d if d > 0.0 else clampf(1.4 + text.length() * 0.055, 2.2, 7.0))
	if figur != null and figur.ok() and wer == "figur":
		figur.a.sprechen(minf(3.0, text.length() * 0.06))
	var wp = personen.get("gv" if wer == "grossvater" else wer, null)          # Lia, Toni, Grossvater im Bild: der Mund bewegt sich
	if wp != null and is_instance_valid(wp):
		wp.sprechen(minf(3.0, text.length() * 0.06))
	if wer == "maggie":
		_maggie_bellt(text)
	var sek := 0.0 if wer == "blinki" and art == "" and _stimme_dialog and stimme_rest() > 0.0 else _stimme(text, wer, art != "")
	if sek > 0.0:
		_sub_bis = maxf(_sub_bis, uhr + sek + 0.4)               # the subtitle stays while the voice speaks
	_log("sag:" + wer)


# ---- the voices (21.11.: Piper, pre-spoken - werkzeuge/stimmen/): German only; since 23.12.2026 everybody speaks («Alle sprechen»):
# narrator, grandfather / father, Lia, Toni, Blinki and the own figure (two voices: the role says woman or man). Maggie barks.
# stimmen.json: «zeilen» {text: {datei, wer}} (the first voices), «figuren» {voice: {text: file}}, «muster» {voice: [[begin, end, file]]}
# = lines with a changing part (name, course, button) that is not spoken. The switch «Stimme» (abenteuer_stimme.gd: an | aus |
# untertitel) counts for all of them.
const STIMMEN := "res://klang/stimmen/"
static var _stimmen_karte = null
var _stimme_player: AudioStreamPlayer = null
var _stimme_bis := 0.0                 # kit clock: when the voice has finished
var _stimme_dialog := false            # the voice speaks a line of the story (not a hint or a reaction)
var _stimme_text := ""
var _stimme_datei_jetzt := ""          # (tests)
var _sag_warte: Array = []             # lines of the story that wait for the voice: [[text, who, until]]


func stimme_rest() -> float:
	"""seconds the voice still speaks (0 = silent: other language, switched off, no voice for the line)"""
	if _stimme_player == null or not (_stimme_player.playing or _stimme_player.stream_paused):
		return 0.0
	return maxf(0.0, _stimme_bis - uhr)


func stimme_von(wer: String) -> String:
	"""the voice of a speaker; the own figure: the role decides (kit_aussehen.gd: it always sets the sex)"""
	if wer != "figur":
		return wer
	return "figur_m" if rolle in ["enkel", "sohn"] else "figur_w"


func stimme_datei(text: String, wer: String) -> String:
	"""the file of a line ("" = no voice)"""
	if _stimmen_karte == null:
		_stimmen_karte = {}
		if FileAccess.file_exists(STIMMEN + "stimmen.json"):
			var j = JSON.parse_string(FileAccess.get_file_as_string(STIMMEN + "stimmen.json"))
			if j is Dictionary:
				_stimmen_karte = j
	var st := stimme_von(wer)
	var e = (_stimmen_karte.get("zeilen", {}) as Dictionary).get(text, null)
	if e is Dictionary and str(e.get("wer", "")) == st:
		return str(e["datei"])
	var f: Dictionary = (_stimmen_karte.get("figuren", {}) as Dictionary).get(st, {})
	if f.has(text):
		return str(f[text])
	for m in (_stimmen_karte.get("muster", {}) as Dictionary).get(st, []):
		if text.length() > str(m[0]).length() + str(m[1]).length() and text.begins_with(str(m[0])) and text.ends_with(str(m[1])):
			return str(m[2])
	return ""


func _stimme(text: String, wer: String, dialog := false) -> float:
	if T.lang() != "de" or preload("res://scripts/abenteuer_stimme.gd").modus() != "an":
		return 0.0
	if text == _stimme_text and stimme_rest() > 0.0:             # the same hint again while it is still spoken: not from the start
		return stimme_rest()
	var datei := stimme_datei(text, wer)
	if datei == "" or not FileAccess.file_exists(STIMMEN + datei):
		return 0.0
	var o := AudioStreamOggVorbis.load_from_buffer(FileAccess.get_file_as_bytes(STIMMEN + datei))
	if o == null:
		return 0.0
	if _stimme_player == null:
		_stimme_player = AudioStreamPlayer.new()
		_stimme_player.bus = "Master"
		add_child(_stimme_player)
	_stimme_player.stream = o
	_stimme_player.volume_db = -2.0
	_stimme_player.play()
	_stimme_bis = uhr + o.get_length() + 0.1
	_stimme_dialog = dialog
	_stimme_text = text
	_stimme_datei_jetzt = datei
	return o.get_length()


func _maggie_bellt(text: String) -> void:
	"""her line «Wuff!»: the real bark from Maggie herself - not when she has just barked (kit_k4.gd _bellen …); what she does,
	«(Maggie …)», stays silent. German only, like the voices"""
	if T.lang() != "de" or not text.begins_with("Wuff") or hund == null or not is_instance_valid(hund):
		return
	if hund.hund == null or not is_instance_valid(hund.hund) or Time.get_ticks_msec() - int(hund.bell_ms) < 1500:
		return
	hund.bellen(hund.ppos(hund.hund), 2 if text.count("Wuff") > 1 else 1)


func ton(nm: String) -> void:
	var k = main.get("klang")
	if k != null and k.has_method("kit_ton"):
		k.kit_ton(nm)


func musik(z: String) -> void:
	musik_z = z
	var k = main.get("klang")
	if k != null and k.has_method("musik_zustand"):
		k.musik_zustand(z)


func film_eintrag(e: Dictionary, sprung: bool) -> void:
	"""film keys of the chapters beyond the camera (kit_regie.gd _eintrag hands them over)"""
	match str(e.get("k", "")):
		"bruecke_einsturz":
			par.bruecke_einsturz(float(e.get("ab_q", 0.0)))
			if not sprung:
				regie.schuetteln(0.6)
		"maggie_sprung":
			if hund != null:
				var von: Vector3 = par.welt(float(e["s"]), float(e["q"]))
				if sprung:
					hund.setzen_welt(figur.pos() + figur.vorne() * 0.8)
				else:
					hund.setzen_welt(von)
					hund.heben(von, par.VL(figur.pos() + Vector3(0, 1.1, 0) + figur.vorne() * 0.35))
					hund.set_meta("sprung_ende", true)
		"qte":
			if not sprung:
				qte = {"id": str(e["id"]), "text": tx(str(e.get("text", "Greifen!"))), "bis": uhr + float(e.get("s", 1.5))}
		"person":
			_person(str(e["id"]), e)
		"person_weg":
			var a = personen.get(str(e["id"]), null)
			if a != null and is_instance_valid(a):
				a.queue_free()
			personen.erase(str(e["id"]))
			_person_ziel.erase(str(e["id"]))
		"zeit":
			_datum_setzen()
			main.set_hour(float(e["h"]))
		"ir":
			if ir_an != bool(e.get("an", false)):
				ir_umschalten()
		"figur_tal":
			film_hang = false
			figur.setzen(par.W(par.G(float(e["x"]), float(e["z"]))))
			if hund != null:
				hund.setzen_welt(par.W(par.G(float(e["x"]) + 1.2, float(e["z"]) + 0.8)))
		"tier":
			if not sprung and bt != null:
				var f: Vector3 = par.G(float(e["tal"][0]), float(e["tal"][1]))
				var t: Vector3 = par.G(float(e["nach_tal"][0]), float(e["nach_tal"][1]))
				main.spawn(str(e.get("art", "fox")), par.W(f), par.W(t))
		"maggie_warnen":
			if hund != null and not sprung:
				hund.warnen(par.welt(float(e["s"]), float(e["q"])), float(e.get("bleib", 0.0)))
		"maggie_warnen_tal":
			if hund != null and not sprung:
				hund.warnen(par.W(par.G(float(e["x"]), float(e["z"]))))
		"ofen":                                            # Kapitel 1: the stove burns
			var ak: Dictionary = par.aktion("ofen")
			if not ak.is_empty():
				par.ofen_an(ak["p"] + (par.tal(2.6, 3.0) - par.tal(1.9, 2.4)), 0.6)
		"ebene":
			_ebene(str(e["id"]), bool(e.get("an", true)))
		"setzen":
			film_hang = false
			figur.setzen(par.welt(float(e["s"]), float(e["q"])))
			if hund != null:
				hund.setzen_welt(par.welt(float(e["s"]) - 0.8, float(e["q"]) + 0.6))
		"wetter":
			main.weather = str(e.get("w", "clear"))
			_trocken_bei_klar()
		"maggie_lauf":
			if hund != null and not sprung:
				hund.zur_figur_laufen(par.welt(float(e["s"]), float(e["q"])), float(e.get("bleib", 0.0)))
		"karte_zeigen":
			hud.karte_bild(str(e.get("teil", "halb")))
		"karte_weg":
			hud.karte_bild("")
		"tier_k1":
			if bt != null:
				var tp: Vector3 = par.G(par.tal(float(e["s"]), float(e["q"])).x, par.tal(float(e["s"]), float(e["q"])).y)
				var lb: Array = e.get("blick", [float(e["s"]) + 1.0, float(e["q"])])
				var tl: Vector2 = par.tal(float(lb[0]), float(lb[1]))
				var tier = par.marmot(tp, par.G(tl.x, tl.y))
				tier.name = "kit_tier"
				personen["tier"] = tier
		"tier_weg":
			var tw = personen.get("tier", null)
			if tw != null and is_instance_valid(tw):
				tw.queue_free()
			personen.erase("tier")
		"ende":
			phase = "ende"
			ziel_text = ""
			Stand.kapitel_fertig(self)                         # (kit_stand.gd: the chapter is done, its badges are kept)
			var nx := naechstes_kapitel(kapitel) if kette else -1
			if nx > 0:                                       # the chain: the next released chapter starts by itself
				hud.ende(T.t("Kapitel %d geschafft – weiter mit Kapitel %d …") % [kapitel, nx], abzeichen.keys(), nx, KETTE_SEK)
			else:
				hud.ende(tx(str(e.get("text", ""))), abzeichen.keys())
			musik("entdeckung")
		_:
			if k3 != null:
				k3.film(e, sprung)


# the story figures as the chapters know them (Integrator 30.11.2026): with the MakeHuman figure in every graphics level
# (figur_pflicht.gd, Sim 3.86.0) sex, hair style and hair colour came by chance - Lia grey-haired. Jacket, trousers, head
# and pack still come from the chapter data («jacke», «look»); a chapter can override any of these in «look».
const STORY_LOOK := {
	"lia": {"sex": "f", "haarfarbe": [0.42, 0.2, 0.1]},
	"gv": {"sex": "m"},
	"toni": {"sex": "m"},
}


func _person(id: String, e: Dictionary) -> void:
	var old = personen.get(id, null)
	if old != null and is_instance_valid(old):
		old.queue_free()
	var p: Vector2 = par.tal(float(e["s"]), float(e["q"]))
	var b: Array = e.get("blick", [float(e["s"]) + 1.0, float(e["q"])])
	var lb: Vector2 = par.tal(float(b[0]), float(b[1]))
	var jc: Array = e.get("jacke", [0.5, 0.5, 0.5])
	var Act = main.Actor
	var lk: Dictionary = (e.get("look", {}) as Dictionary).duplicate()   # the own look of a story figure (hat, plait, pack)
	if lk.has("hose"):
		lk["trousers"] = Color(float(lk["hose"][0]), float(lk["hose"][1]), float(lk["hose"][2]))
		lk.erase("hose")
	lk["schoen"] = true                                    # figur_pflicht.gd: Story-Figuren (Lia, Grossvater …) immer MakeHuman
	for k in (STORY_LOOK.get(id, {}) as Dictionary):        # who the figure is (MakeHuman would choose by chance otherwise)
		if not lk.has(k):
			lk[k] = STORY_LOOK[id][k]
	var fg: Dictionary = preload("res://scripts/kit_aussehen.gd").person(main, id)   # das neue Aussehen (figur_kopf.gd)
	if not fg.is_empty():
		lk["figur"] = fg
	if not lk.has("haar"):                                 # the hair style of the MakeHuman figure (it has no plait: long)
		lk["haar"] = {"zopf": "lang", "lang": "lang", "kurz": "kurz"}.get(str(lk.get("kopf", "")), "")
		if str(lk["haar"]) == "":
			lk.erase("haar")
	Act.npc_look = lk
	var g0: Vector3 = par.G(p.x, p.y)
	if e.has("y_see"):                                     # Kapitel 3: on the Seeblock (its top over the lake)
		g0.y = par.see_y() + float(e["y_see"])
	var a = par.actor("person", g0, par.G(lb.x, lb.y), 1.3, Color(float(jc[0]), float(jc[1]), float(jc[2])))
	Act.npc_look = {}
	a.name = "kit_" + id
	personen[id] = a


func _personen_tick(dt: float) -> void:
	for id in _person_ziel.keys():
		var a = personen.get(id, null)
		if a == null or not is_instance_valid(a):
			_person_ziel.erase(id)
			continue
		var q: Vector3 = par.VL(_person_ziel[id])
		if par.walk(a, Vector3(q.x, 0, q.z), 2.2, dt):
			_person_ziel.erase(id)
			regie.zug_fertig(id)


func zeitlupe(f: float, s: float) -> void:
	regie.zeitlupe(f, s)


func wasser(p: Vector3) -> void:
	ton("platsch")
	merke("nass")
	sag(tx("Platsch! Nasse Füsse … zurück zum letzten Punkt."), "blinki")


func merke(id: String) -> void:
	merker[id] = true


func aktion_fertig(id: String) -> void:
	erledigt[id] = true
	if par != null:
		par.erledigt[id] = true
	_log("aktion:" + id)
	var ak: Dictionary = par.aktion(id) if par != null else {}
	if not ak.is_empty():
		_aktion_effekt(str(ak["art"]), ak)


# ---- Kapitel 1 (Phase 2, 21.11.2026): the new actions - all here, kit_figur.gd stays as it is (its default branch calls
# aktion_fertig); the attic as a level, the headlamp, Maggie fetches, the backpack ------------------------------------------
var lampe_an := false
var _lampe: SpotLight3D = null


func _aktion_effekt(art: String, ak: Dictionary) -> void:
	match art:
		"lampe":
			lampe_schalten(not lampe_an)
		"runter":
			_ebene(str(ak["d"].get("ebene", "")), false)
			var n: Array = ak["d"]["nach"]
			figur.setzen(par.welt(float(n[0]), float(n[1])))
			figur.geh_zu("boden")
		"maggie_such":
			_maggie_holt(ak["d"])
		"moveeye", "ofen":
			pass                                           # (the step's film does the rest)
		_:
			if k3 != null:
				k3.aktion(art, ak)


func lampe_schalten(on: bool) -> void:
	lampe_an = on
	if on and _lampe == null and figur != null and figur.ok():
		_lampe = SpotLight3D.new()
		_lampe.spot_range = 9.0
		_lampe.spot_angle = 26.0
		_lampe.light_energy = 2.2
		_lampe.light_color = Color(1.0, 0.96, 0.88)
		_lampe.shadow_enabled = false
		var hd: Node3D = figur.a.head if figur.a.head != null else figur.a
		hd.add_child(_lampe)
		_lampe.position = Vector3(0, 0.12, -0.12)
		_lampe.rotation = Vector3(-0.25, 0, 0)
	if _lampe != null:
		_lampe.visible = on
	ton("klick" if on else "klick")


func _lampe_tick() -> void:
	"""the finds that only the headlamp shows: visible in its cone (35°, 7 m)"""
	if par == null or par.nur_lampe.is_empty():
		return
	var fp: Vector3 = figur.pos()
	var fw: Vector3 = figur.vorne()                          # the lamp looks where the figure looks (a little down: the floor ahead)
	fw.y = 0.0
	for n in par.nur_lampe:
		if not is_instance_valid(n) or bool(n.get_meta("genommen", false)):
			continue
		var to: Vector3 = (n as Node3D).global_position - fp
		var vh := Vector3(to.x, 0, to.z)
		var nah: bool = vh.length() < 0.6                   # right at the feet: lit
		var hell: bool = lampe_an and absf(to.y) < 2.0 and vh.length() < 7.0 and (nah or fw.normalized().dot(vh.normalized()) > cos(deg_to_rad(40.0)))
		if hell != (n as Node3D).visible:
			(n as Node3D).visible = hell


func _ebene(id: String, on: bool) -> void:
	"""a level of the chapter (the attic): its floors on / off; Maggie comes along («Terrier können keine Leitern.» – she can)"""
	if par == null or id == "":
		return
	par.ebene(id, on)
	if hund != null and figur != null:
		hund.setzen_welt(figur.pos() + figur.vorne().cross(Vector3.UP) * 0.7)
	if not on and lampe_an:
		lampe_schalten(false)


var _decke_boden := {}


func raum_klemmen(p: Vector3) -> Vector3:
	"""the camera stays inside the room the figure is in (Kapitel 1: the hut, DECKEN) - 0.4 m from its walls"""
	if par == null or figur == null:
		return p
	var fs: Vector2 = par.sq_von(figur.pos())
	for dc in daten.get_script_constant_map().get("DECKEN", []):
		var ls := float(dc["ls"])
		var lq := float(dc["lq"])
		if absf(fs.x - float(dc["s"])) < ls and absf(fs.y - float(dc["q"])) < lq:
			var sq: Vector2 = par.sq_von(p)
			var s2 := clampf(sq.x, float(dc["s"]) - ls + 0.5, float(dc["s"]) + ls - 0.5)
			var q2 := clampf(sq.y, float(dc["q"]) - lq + 0.5, float(dc["q"]) + lq - 0.5)
			if s2 != sq.x or q2 != sq.y:
				var w: Vector3 = par.welt(s2, q2)
				return Vector3(w.x, p.y, w.z)
	return p


func decke_bei(w: Vector3, figur_y: float) -> float:
	"""the ceiling over a world point for the camera (Kapitel 1: the hut - under the attic floor in the room, under the roof in
	the attic), INF = open sky"""
	if par == null:
		return INF
	var L: Array = daten.get_script_constant_map().get("DECKEN", [])
	for i in range(L.size()):
		var dc: Dictionary = L[i]
		var sq: Vector2 = par.sq_von(w)
		if absf(sq.x - float(dc["s"])) < float(dc["ls"]) and absf(sq.y - float(dc["q"])) < float(dc["lq"]):
			if not _decke_boden.has(i):                       # the floor of the room (measured once, before any level is on)
				_decke_boden[i] = par.y_welt(par.boden_tal(par.tal(float(dc["s"]), float(dc["q"])))) if not bool(par.ebene_an.get("dach", false)) else figur_y - 2.5
			var boden: float = float(_decke_boden[i])
			var auf_boden := figur_y - boden
			return boden + (float(dc["oben"]) if auf_boden > float(dc["trenn"]) else float(dc["unten"]))
	return INF


var _tiere_t := 0.0


func _tiere_weg() -> void:
	"""Kapitel 1: no cow or sheep of the valley walks into the hut (in the attic they stood on its floor) - every 2 s"""
	_tiere_t -= get_process_delta_time()
	if _tiere_t > 0.0 or main.visitors == null:
		return
	_tiere_t = 2.0
	var mitte: Vector3 = par.welt(0.0, 0.0)
	for v in main.visitors.get_children():
		if v == figur.a or v == (hund.hund if hund != null else null) or not v.has_method("is_animal") or personen.values().has(v):
			continue
		if v.is_animal() and (v as Node3D).global_position.distance_to(mitte) < 14.0 and not v.has_meta("kit_hund"):
			v.queue_free()
	# the tarp of the sim scene (simreal: blue cloth on two poles beside the tent) stood in front of the hut and the marmot
	var sr = main.scenes.root if main.get("scenes") != null else null
	if sr != null:
		for n in sr.get_children():
			if n is MeshInstance3D and n.visible and (n as Node3D).global_position.distance_to(mitte) < 14.0 \
					and (n as MeshInstance3D).get_aabb().get_longest_axis_size() < 3.0:
				n.visible = false
				n.set_meta("kit_versteckt", true)
				_versteckt.append(n)


var _versteckt: Array = []


func _dach_tick() -> void:
	"""under a roof (the camera in the hut): no rain drops and splashes in the picture (the sound stays outside)"""
	if not daten.get_script_constant_map().has("DECKEN"):
		return
	_tiere_weg()
	var cam: Camera3D = main.view_cam
	var drin: bool = cam != null and decke_bei(cam.global_position, figur.pos().y) < INF
	for n in [main.get("rain"), main.get("splashes")]:
		if n != null and is_instance_valid(n) and (n as Node3D).visible == drin:
			(n as Node3D).visible = not drin


func _ebene_tick() -> void:
	"""up the ladder of the hut: at the top the attic counts (the floors) and the step «up» is done"""
	if par == null or not par.ebenen_decks.has("dach"):
		return
	if figur.zustand in ["leiter", "klettern"] and str(figur.akt.get("d", {}).get("ding", "")) == "dachleiter" and not bool(par.ebene_an.get("dach", false)):
		var top: float = par.top_welt("dachleiter")
		if figur.pos().y > top - 1.0:
			_ebene("dach", true)
	if bool(par.ebene_an.get("dach", false)) and figur.zustand == "boden" and not erledigt.has("dach_hoch_oben"):
		aktion_fertig("dach_hoch_oben")
		sag(tx("Terrier können keine Leitern. – Wuff! – Gut, dann eben doch."), "blinki")


func _maggie_holt(d: Dictionary) -> void:
	"""«Maggie, such!»: she runs to the wood pile, digs, and brings back the find"""
	if hund == null:
		fund(str(d["ding"]))
		return
	var z: Array = d["ziel"]
	var ziel: Vector3 = hund.VL(par.welt(float(z[0]), float(z[1])))
	var zu: Vector3 = hund.VL(figur.pos() + figur.vorne() * 0.8)
	var id := str(d["ding"])
	hund.modus = "folgen"
	hund._aktion([{"t": "walk", "p": Vector3(ziel.x, 0, ziel.z), "spd": 2.6}, {"t": "idle", "k": "sniff", "s": 1.2},
		{"t": "idle", "k": "dig", "s": 1.6}, {"t": "bark", "n": 1},
		{"t": "walk", "p": Vector3(zu.x, 0, zu.z), "spd": 2.4},
		{"t": "call", "fn": func(): fund(id)}])
	sag(tx("Maggie, such!"), "figur")


func _wahl_zeigen() -> void:
	var L: Array = []
	for r in daten.get_script_constant_map().get("RUCKSACK", []):
		L.append([str(r[0]), tx(str(r[1]))])
	hud.wahl(tx(str(schritt.get("titel", "Wähle"))), L, int(schritt.get("n", 3)), func(ids: Array):
		for i in ids:
			merke("rucksack_" + str(i))
		preload("res://scripts/spielstand.gd").set_setting("k_rucksack", ids)
		_log("rucksack:" + ",".join(ids))
		_naechster_schritt())


func fund(id: String) -> void:
	if funde.has(id):
		return
	var fd: Dictionary = par.dinge.get(id, {}).get("d", {})
	if bool(fd.get("nur_ir", false)) and not ir_an:
		sag(tx("Hier ist nichts zu sehen … im normalen Licht."), "figur")
		return
	funde[id] = true
	aktion_fertig(id)
	par.fund_weg(id)
	if par.dinge.has(id) and par.dinge[id]["node"] != null:
		(par.dinge[id]["node"] as Node).set_meta("genommen", true)   # (the headlamp does not show it again)
	figur.a.aktion("aufheben", 1.4)
	var f: Array = daten.FUNDE.get(id, [id, ""])
	hud.toast(T.t("Gefunden: %s") % tx(str(f[0])), 3.5)
	ton("fund")
	var alle := not (daten.FUNDE_ALLE as Array).is_empty()
	for f2 in daten.FUNDE_ALLE:
		alle = alle and funde.has(f2)
	if alle and (daten.ABZEICHEN as Dictionary).has("alle_funde"):   # (Kapitel 1 has «Stöberer» for it: no toast «alle_funde»)
		abzeichen_geben("alle_funde")


func abzeichen_geben(id: String) -> void:
	if abzeichen.has(id):
		return
	abzeichen[id] = true
	var a: Array = daten.ABZEICHEN.get(id, [id, ""])
	hud.toast(T.t("Abzeichen: %s") % T.t(str(a[0])), 4.0)
	ton("abzeichen")


func figur_setzen(sv: float, qv: float) -> void:
	film_hang = false
	figur.setzen(par.welt(sv, qv), par.yaw_achse())
	if hund != null and hund.modus in ["folgen", "warten"]:
		hund.setzen_welt(par.welt(sv - 1.5, qv + 1.0))


func film_haengen(sv: float, qv: float) -> void:
	"""the cold open: the figure hangs at the edge of the thing under [s, q]"""
	var id: String = par.ding_bei(par.welt(sv, qv))
	var top: float = par.top_welt(id) if id != "" else par.welt(sv, qv).y
	var me: Vector3 = par.welt(sv, qv)
	film_hang_p = Vector3(me.x, top, me.z)
	var inner: Vector3 = par.welt(sv, qv - 0.8)
	film_hang_auf = Vector3(inner.x, top, inner.z)
	film_hang = true
	figur.akt = {"griff": film_hang_p, "auf": film_hang_auf, "art": "rand", "von": {}}


func spiel_haengen() -> void:
	"""the film ends hanging: the player pulls up"""
	figur.hoch = 0.0
	figur.akt = {"griff": film_hang_p, "auf": film_hang_auf, "art": "rand", "von": {}}


func zug(wer: String, w: Vector3, sofort: bool) -> void:
	if wer == "maggie" and hund != null:
		if sofort:
			hund.setzen_welt(w)
			regie.zug_fertig("maggie")
		else:
			hund.zur_figur_laufen(w)
	elif wer == "figur":
		if sofort:
			figur.setzen(w)
			regie.zug_fertig("figur")
		else:
			_figur_zug = w
			film_run = bool(regie.film_eintrag_jetzt.get("rennen", false)) if regie.get("film_eintrag_jetzt") is Dictionary else false
	elif personen.has(wer):
		if sofort:
			var q: Vector3 = par.VL(w)
			par.place(personen[wer], Vector3(q.x, 0, q.z))
			regie.zug_fertig(wer)
		else:
			_person_ziel[wer] = w


var _figur_zug = null
var film_run := false


# ---- Maggie --------------------------------------------------------------------------------------------------------------------
func spieler_pos() -> Vector3:
	return figur.pos() if figur != null and figur.ok() else main.view_cam.global_position


func region_aktiv() -> String:
	return ""


func hund_pos() -> Vector3:
	return hund.welt() if hund != null else spieler_pos()


func hund_heading() -> float:
	return hund.heading() if hund != null else 0.0


func hund_tempo() -> float:
	return float(hund.tempo) if hund != null else 0.0


func _sperrt(id: String) -> bool:
	return par.dinge.has(id) and str(par.dinge[id]["d"]["art"]) in ["wand", "tor"] and not (par.dinge[id]["decks"] as Array).is_empty()


func maggie_frei(a: Vector2, b: Vector2) -> bool:
	"""can Maggie walk straight from a to b (valley)? Walls and closed gates stop her"""
	if k3 != null and k3.has_method("maggie_frei"):
		return k3.maggie_frei(a, b)                        # Kapitel 6: the gap, the high step
	for id in par.dinge:
		if not _sperrt(str(id)):
			continue
		for dk in par.dinge[id]["decks"]:
			for i in range(1, 9):
				if par._in(dk, a.lerp(b, i / 8.0), 0.1):
					return false
	return true


func maggie_hoehe(v: Vector2):
	"""on a stone / step: its top (valley height), else null (the ground)"""
	var id: String = par.ding_bei(par.welt_abs(par.sq(v).x, par.sq(v).y, 0.0))
	if id == "" or _sperrt(id):
		return null
	return float(par.dinge[id]["top"])


func maggie_boden(von: Vector2, nach: Vector2, y_jetzt := -1.0e9):
	"""steering Maggie: false = blocked; else the height to keep (null = the ground). The window of a wall lets her
	through at the height of the ledge; down from a ledge she jumps; up only onto low things"""
	if k3 != null and k3.has_method("maggie_boden"):
		return k3.maggie_boden(von, nach, y_jetzt)          # Kapitel 5: the hole in the wall of the cleft; Kapitel 6: the valley
	var sqn: Vector2 = par.sq(nach)
	var ak: Dictionary = par.aktion("maggie_spalt")
	var ziel: Array = ak["d"]["ziel"] if not ak.is_empty() else [0, 0]
	if absf(sqn.x - float(ziel[0])) > 6.0 or absf(sqn.y) > 8.5:
		return false
	var hv = maggie_hoehe(von)
	if y_jetzt > par._H(von.x, von.y) + 0.3:
		hv = y_jetzt                                         # up on a ledge / in the window: she keeps her height
	var hn_id: String = par.ding_bei(par.welt_abs(sqn.x, sqn.y, 0.0))
	if hn_id != "" and _sperrt(hn_id):
		var d: Dictionary = par.dinge[hn_id]["d"]
		var fe = d.get("fenster", null)
		if fe is Array and absf(sqn.y - float(fe[0])) < float(fe[1]) and hv != null:
			return hv                                        # through the window at ledge height
		if fe is Array and absf(sqn.y - float(fe[0])) < float(fe[1]) + 0.3 and par.sq(von).x > float(d["s"]) and sqn.x >= par.sq(von).x - 0.05:
			return null                                      # just down behind the wall: on and away from it (3.73.0 she stuck here)
		return false
	if hn_id != "":
		var top := float(par.dinge[hn_id]["top"])
		var cur: float = hv if hv != null else bt.H(von.x, von.y)
		if top - cur > 0.6:
			return false
		return top
	if hv != null and not ak.is_empty() and sqn.x < float(ak["d"].get("hinter_wand", 37.5)) - 0.4 and ak["d"].has("fenster"):
		# up on the ledge, still this side of the wall: no jumping off into the gap - only on towards the window
		# (the owner, 3.73.0: she fell into the gap in front of the hole and never got through)
		var fq := float(ak["d"]["fenster"][1])
		var g0: float = bt.H(nach.x, nach.y)
		if float(hv) - g0 > 0.3 and absf(sqn.y - fq) > 0.45:
			return false
	if hv != null:
		var g: float = bt.H(nach.x, nach.y)
		if float(hv) - g > 0.05:
			var past_wall := true
			for id in par.dinge:
				if _sperrt(str(id)) and absf(sqn.x - par.sq(par.dinge[id]["c"]).x) < 0.7:
					past_wall = false
			if not past_wall:
				return hv                                    # still in the window
	return null


# ---- jederzeit Maggie steuern (Besitzer 29.11.2026, 11:51) -------------------------------------------------------------------
func belegung():
	"""die Belegung von «Frei erkunden» (Profile in user://erkunden_tasten.json), einmal pro Start gelesen"""
	if _belegung == null:
		_belegung = ETasten.steu_neu()
	return _belegung


var _sprint := false


func maggie_tasten() -> Array:
	"""[Taste, Controller-Knopf] für «Person ⇄ Maggie» aus der Belegung (Hilfe im Pausenmenü)"""
	var p: Dictionary = belegung().prof()
	var k := int((p["tasten"] as Dictionary).get("wechsel", 0))
	var b: Dictionary = (p["pad"] as Dictionary).get("wechsel", {})
	return [OS.get_keycode_string(k) if k != 0 else "–", ETasten.Steu.pad_text(b, ETasten.Steu.ps_erkannt(main))]


func pad_hilfe() -> String:
	"""die Controller-Zeile der Hilfe: PS5-Standard oder klassisch, mit PS-Symbolen bei einem PlayStation-Controller"""
	var ps: bool = ETasten.Steu.ps_erkannt(main)
	var g := ["✕", "□", "○", "△"] if ps else ["A", "X", "B", "Y"]
	if pad_ps5():
		return T.t("Controller: linker Stick gehen · rechter Stick umschauen · %s springen / greifen · %s Aktion · %s ducken · L3 sprinten · R2 Foto · %s Maggie · Options Pause") % g
	return T.t("Controller: linker Stick gehen · rechter Stick umschauen · A springen / greifen · X Aktion · R2 rennen · Start Pause")


func pad_ps5() -> bool:
	"""PS5-Standard der Belegung (erkunden_tasten.gd: Gehen auf dem linken Stick)? Sonst die klassische Art"""
	var b: Dictionary = (belegung().prof()["pad"] as Dictionary).get("vor", {})
	return str(b.get("t", "")) == "achse" and int(b.get("i", -1)) in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]


func _wechsel_taste() -> int:
	return int((belegung().prof()["tasten"] as Dictionary).get("wechsel", 0))


func _wechsel_pad(pm) -> bool:
	var b: Dictionary = (belegung().prof()["pad"] as Dictionary).get("wechsel", {})
	if b.is_empty():
		return false
	if str(b["t"]) == "knopf":
		var nm: String = ETasten.GB_NAME.get(int(b["i"]), "")
		return nm != "" and pm.btn(nm)
	var v := 0.0
	for d in pm.devices():
		v = maxf(v, float(pm.raw_axis(int(b["i"]), d)) * float(b.get("d", 1)))
	return v > 0.6


func maggie_sperre() -> String:
	"""warum man jetzt nicht zu Maggie wechseln kann ("" = es geht): Filmszenen, Rückblenden, Rätsel der Figur …"""
	if hund == null or hund.hund == null or not is_instance_valid(hund.hund):
		return "Maggie ist nicht dabei"
	if phase == "film" or not qte.is_empty() or _figur_zug is Vector3:
		return "Filmszene"
	if phase != "spiel":
		return "Gerade nicht"
	if karte_an:
		return "Erst die Karte fertig lesen"
	if steuer_maggie and not maggie_gesteuert:
		return "Hier steuerst du Maggie schon für die Aufgabe"
	if figur == null or not figur.ok() or str(figur.zustand) != "boden":
		return "Erst festen Boden unter den Füssen"
	if not maggie_gesteuert and str(hund.modus) in ["getragen", "oben", "warten"]:
		return "Maggie gehört gerade zur Geschichte"
	if str(hund.get("zustand_hund")) == "aktion":
		return "Maggie ist gerade beschäftigt"
	if bool(schritt.get("maggie_sperre", false)):
		return "Das löst du selbst"
	if k3 != null and k3.has_method("maggie_sperre"):
		var r: String = k3.maggie_sperre()
		if r != "":
			return r
	return ""


func maggie_wechsel(on: bool, still := false) -> bool:
	"""Figur ⇄ Maggie (Taste der Belegung, Controller, Knopf «Maggie»); gesperrt = kurzer Hinweis, false"""
	if on == maggie_gesteuert:
		return true
	if on:
		var gr := maggie_sperre()
		if gr != "":
			if uhr - _sperre_meldung_t > 0.8:
				_sperre_meldung_t = uhr
				hud.toast(T.t("Maggie steuern geht gerade nicht") + " · " + T.t(gr), 3.0)
			_log("maggie_frei_gesperrt:" + gr)
			return false
		if maggie_abstand() > MAGGIE_NAH:                  # zu weit weg: zuerst rufen, dann umschalten (_process)
			if _ruf_bis > 0.0:
				_ruf_bis = 0.0
				hud.toast(T.t("Rufen abgebrochen"), 2.0)
				return false
			_ruf_bis = uhr + 30.0
			hund.modus = "folgen"
			hud.toast(T.t("Maggie kommt … ({m} m) – dann steuerst du sie", {"m": int(maggie_abstand())}), 3.0)
			_log("maggie_gerufen")
			return false
		_ruf_bis = 0.0
		maggie_gesteuert = true
		steuer_maggie = true
		_maggie_auto = false
		hund.modus = "gesteuert"
		regie.zu_maggie(true)
		var k := Steu_text(_wechsel_taste())
		hud.toast(T.t("Du steuerst jetzt Maggie") + (" · %s = %s" % [k, T.t("zurück zur Figur")] if k != "" else ""), 3.0)
		_log("maggie_gesteuert:an")
		return true
	maggie_gesteuert = false
	steuer_maggie = false
	if hund != null:
		hund.modus = "folgen"
	regie.zu_maggie(false)
	if not still:
		hud.toast(T.t("Du steuerst wieder die Figur"), 2.0)
	_log("maggie_gesteuert:aus")
	return true


func maggie_abstand() -> float:
	"""m (flach) zwischen Figur und Maggie (-1 = nicht dabei)"""
	if hund == null or hund.hund == null or not is_instance_valid(hund.hund) or figur == null or not figur.ok():
		return -1.0
	var hw: Vector3 = hund.welt()
	var fp: Vector3 = figur.pos()
	return Vector2(hw.x - fp.x, hw.z - fp.z).length()


static func Steu_text(code: int) -> String:
	return OS.get_keycode_string(code) if code != 0 else ""


func _figur_folgt(ein: Dictionary) -> Dictionary:
	"""die Figur, während man Maggie steuert: geht hinter ihr her (bleibt ≈ 1.8 m hinter ihr), sonst steht sie"""
	var o := {"mv": Vector2.ZERO, "run": false, "sprung": false, "sprung_h": false, "aktion": false, "vor": 0.0, "quer": 0.0,
			"look": ein.get("look", Vector2.ZERO), "zoom": ein.get("zoom", 0.0), "foto": ein.get("foto", false)}
	var hw: Vector3 = hund.welt()
	var fp: Vector3 = figur.pos()
	var d := Vector2(hw.x - fp.x, hw.z - fp.z)
	if d.length() > 30.0:                                   # (an einer Wand hängen geblieben): hinter Maggie wieder dazu
		var nd := d.normalized()
		figur.setzen(hw - Vector3(nd.x, 0, nd.y) * 1.6)
		return o
	if d.length() > 2.0:
		o["mv"] = d.normalized() * clampf((d.length() - 1.6) / 1.0, 0.35, 1.0)
		o["run"] = d.length() > 5.0
		o["vor"] = (o["mv"] as Vector2).length()
	return o


func maggie_boden_frei(von: Vector2, nach: Vector2, y_jetzt := -1.0e9):
	"""frei steuern: false = gesperrt (Wand, hoher Block, zu weit von der Figur), sonst die Höhe (null = Boden)"""
	var fp: Vector3 = hund.VL(figur.pos())
	if Vector2(nach.x - fp.x, nach.y - fp.z).length() > 25.0 and Vector2(nach.x - fp.x, nach.y - fp.z).length() > Vector2(von.x - fp.x, von.y - fp.z).length():
		return false                                         # (an der Leine der Geschichte: nicht weiter als 25 m weg)
	var sqn: Vector2 = par.sq(nach)
	var hn_id: String = par.ding_bei(par.welt_abs(sqn.x, sqn.y, 0.0))
	var hv = maggie_hoehe(von)
	if y_jetzt > par._H(von.x, von.y) + 0.3:
		hv = y_jetzt
	if hn_id != "" and _sperrt(hn_id):
		return false
	if hn_id != "":
		var top := float(par.dinge[hn_id]["top"])
		var cur: float = hv if hv != null else bt.H(von.x, von.y)
		if top - cur > 0.6:
			return false
		return top
	return null


func maggie_heben(d: Dictionary) -> void:
	if hund == null:
		aktion_fertig("maggie_heben")
		return
	var na: Array = d["nach"]
	var e: Dictionary = par.dinge[str(d["ding"])]
	var t: Vector2 = par.tal(float(na[0]), float(na[1]))
	hund.heben(figur.pos() + figur.vorne() * 0.6, Vector3(t.x, float(e["top"]), t.y))
	sag(tx("Hopp!"), "figur")


func _maggie_steuern(on: bool) -> void:
	maggie_gesteuert = false                                   # eine Steuerstelle des Kapitels geht vor (bleibt, wie sie war)
	steuer_maggie = on
	_maggie_auto = false
	if on:
		figur.geh_zu("steuern")
		regie.zu_maggie(true)
		hud.toast(T.t("Du steuerst jetzt Maggie"), 3.0)
	else:
		figur.geh_zu("boden")
		regie.zu_maggie(false)
		if hund != null:
			hund.modus = "folgen"


func _maggie_ziel_pruefen(fertig_machen := false) -> void:
	"""within 1.3 m of the bolt: done (no button needed); once she is through the window and down on the far side she walks
	the last metres by herself (the owner got stuck here, 21.11.)"""
	if k3 != null and k3.has_method("maggie_ziel_pruefen"):
		k3.maggie_ziel_pruefen(fertig_machen)
		return
	var ak: Dictionary = par.aktion("maggie_spalt")
	if ak.is_empty() or hund == null:
		return
	var z: Array = ak["d"]["ziel"]
	var hp: Vector3 = hund.ppos(hund.hund)
	var hs: Vector2 = par.sq(Vector2(hp.x, hp.z))
	var hy: float = hund.VL(hund.hund.global_position).y
	var unten: bool = hy < par._H(hp.x, hp.z) + 0.3
	if not _maggie_auto and hs.x < float(ak["d"].get("hinter_wand", 37.5)) - 0.4 and erledigt.has("maggie_heben") and hy < _sims_top() - 0.6:
		maggie_zurueck()                                    # fell off the ledge this side of the wall: back up onto it
		return
	if not _maggie_auto and hs.x > float(ak["d"].get("hinter_wand", 37.5)) and unten and hs.distance_to(Vector2(float(z[0]), float(z[1]))) >= 1.3:
		_maggie_auto = true
		var zt: Vector2 = par.tal(float(z[0]), float(z[1]))
		hund.modus = "folgen"
		hund._aktion([{"t": "walk", "p": Vector3(zt.x, 0, zt.y), "spd": 2.6}])
		sag(tx("Drüben! Maggie läuft zum Riegel."), "figur")
		return
	if hs.distance_to(Vector2(float(z[0]), float(z[1]))) < 1.3 or (fertig_machen and _maggie_auto):
		_maggie_auto = false
		hund.bellen(hp, 2)
		hund.idle(hund.hund, "root", 1.2)
		_maggie_steuern(false)
		aktion_fertig("maggie_spalt")
		abzeichen_merk_maggie()


var maggie_zurueck_n := 0


func _sims_top() -> float:
	"""the valley height of the ledge she was lifted onto (-INF without one)"""
	var hk: Dictionary = par.aktion("maggie_heben")
	if hk.is_empty() or not par.dinge.has(str(hk["d"]["ding"])):
		return -INF
	return float(par.dinge[str(hk["d"]["ding"])]["top"])


func maggie_zurueck() -> void:
	"""recovery while steering: Maggie is down on the ground in front of the wall - she is lifted back onto the ledge"""
	var hk: Dictionary = par.aktion("maggie_heben")
	if hk.is_empty() or hund == null:
		return
	var na: Array = hk["d"]["nach"]
	var e: Dictionary = par.dinge[str(hk["d"]["ding"])]
	var t: Vector2 = par.tal(float(na[0]), float(na[1]))
	maggie_zurueck_n += 1
	hund.place(hund.hund, Vector3(t.x, float(e["top"]), t.y), true)
	hund.modus = "oben"
	sag(tx("Hoppla! Nochmal, Maggie – rauf auf den Sims."), "figur")


func abzeichen_merk_maggie() -> void:
	merke("maggie_riegel")


func _licht() -> void:
	"""warm stylised light and some depth in the gorge (art pass 21.11.): main._update_sky sets the light every 0.5 s,
	this sets absolute values after it every frame (nothing adds up); stop() calls main._update_sky() again"""
	if main.env == null or main.sun == null or ir_an:
		return
	var tag := clampf(float(main.sun.light_energy) / 1.4, 0.0, 1.0)
	if tag < 0.05:
		if kapitel == 1:                                     # Kapitel 1 at the hut: a moonlit night one can read (21.11.)
			main.env.ambient_light_color = Color(0.36, 0.44, 0.62)
			main.env.ambient_light_energy = maxf(float(main.env.ambient_light_energy), 0.75)
			main.env.tonemap_exposure = 1.3
		return                                               # the night stays as main makes it
	# balanced (owner 21.11.: «nicht ausgewaschen, nicht hart»): a warm, softer sun, a cooler sky fill for depth in the
	# shade, filmic tone mapping with a little headroom (no white-clipped rock on bright laptop screens), light haze
	main.sun.light_color = Color(1.0, 0.9, 0.78)
	main.sun.light_energy = minf(float(main.sun.light_energy), 1.15)
	main.env.ambient_light_color = Color(0.62, 0.66, 0.74)
	main.env.ambient_light_energy = clampf(float(main.env.ambient_light_energy), 0.55, 0.75)
	main.env.fog_light_color = Color(0.86, 0.8, 0.7) * (0.15 + 0.85 * tag)
	main.env.fog_density = maxf(float(main.env.fog_density), 0.0035)
	main.env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	main.env.tonemap_exposure = 0.95
	main.env.tonemap_white = 5.0
	main.env.glow_intensity = 0.35


var ir_an := false
var land: Node3D = null              # schlucht_optik.gd (the look of Kapitel 2, 4, 5), null = as before


# ---- the map piece over the landscape (cairn puzzle) ------------------------------------------------------------------------
func karte_start(d: Dictionary) -> void:
	karte_an = true
	var z: Array = d["richtung_tal"]
	_karte = {"ziel": Vector2(float(z[0]), float(z[1])), "gut": 0.0}
	figur.geh_zu("steuern")
	regie.drag_t = uhr + 1000.0                             # the camera does not swing back by itself
	hud.karte(true)


func _karte_tick(dt: float, ein: Dictionary) -> void:
	var cam: Camera3D = main.view_cam
	var fw: Vector3 = bt.tal.global_transform.basis.inverse() * (-cam.global_transform.basis.z)
	var me: Vector2 = par.tal_von(figur.pos())
	var to: Vector2 = (_karte["ziel"] as Vector2) - me
	var diff := wrapf(atan2(to.x, -to.y) - atan2(fw.x, -fw.z), -PI, PI)
	hud.karte_lage(diff)
	if absf(diff) < 0.2:
		_karte["gut"] = float(_karte["gut"]) + dt
	else:
		_karte["gut"] = 0.0
	if kinder and absf(diff) < 0.5:
		_karte["gut"] = float(_karte["gut"]) + dt
	if float(_karte["gut"]) > 0.8:
		karte_ende(true)
	elif bool(ein.get("aktion", false)) and uhr - float(_karte.get("t0", -10.0)) > 0.4:
		karte_ende(false)


func karte_ende(ok: bool) -> void:
	karte_an = false
	hud.karte(false)
	figur.geh_zu("boden")
	regie.drag_t = uhr
	if ok:
		aktion_fertig("karte")
		ton("fund")


# ---- MoveEye at the camp: IR light, photo ------------------------------------------------------------------------------------
var _ir_kegel: MeshInstance3D = null


func _ir_kegel_setzen(on: bool) -> void:
	"""the IR light of MoveEye as a visible cone (in the IR view it shines), from the head towards the marked rock"""
	if _ir_kegel != null and is_instance_valid(_ir_kegel):
		_ir_kegel.queue_free()
	_ir_kegel = null
	if not on or main.head == null:
		return
	var ziel: Vector3 = par.welt_abs(0, 0, 0)
	if par.dinge.has("ir_fels"):
		var c: Vector2 = par.dinge["ir_fels"]["c"]
		ziel = par.W(par.G(c.x, c.y, 0.6))
	var von: Vector3 = (main.head as Node3D).global_position
	var L := maxf(1.0, von.distance_to(ziel) + 1.0)
	var cm := CylinderMesh.new()
	cm.top_radius = 0.06
	cm.bottom_radius = L * 0.28
	cm.height = L
	cm.radial_segments = 16
	cm.cap_bottom = false
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mt.albedo_color = Color(0.55, 0.42, 0.42, 0.16)
	mt.cull_mode = BaseMaterial3D.CULL_DISABLED
	_ir_kegel = MeshInstance3D.new()
	_ir_kegel.mesh = cm
	_ir_kegel.material_override = mt
	_ir_kegel.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ir_kegel)
	var ax := (ziel - von).normalized()
	var side := ax.cross(Vector3.UP if absf(ax.y) < 0.95 else Vector3.RIGHT).normalized()
	_ir_kegel.global_transform = Transform3D(Basis(side, -ax, side.cross(-ax)).orthonormalized(), von + ax * L * 0.5)


func ir_umschalten() -> void:
	ir_an = not ir_an
	hud.farbe("ir" if ir_an else "")
	par.ir_sichtbar(ir_an)
	_ir_kegel_setzen(ir_an)
	if ir_an:
		aktion_fertig("ir")
		sag(tx("MoveEye: IR-Licht an."), "blinki")


func sicht_an() -> bool:
	"""MoveEye's IR light or thermal picture colours the screen (Kapitel 2, 5, 6: IR; Kapitel 4, 6: thermal picture)"""
	return ir_an or (k3 != null and is_instance_valid(k3) and k3.get("waerme_an") == true)


func sicht_normal(meldung := false) -> void:
	"""the normal picture again: IR light and thermal picture off (30.11.2026: after the cracks of Kapitel 6 the green IR
	picture stayed over the whole valley - the IR action is only offered at the cracks). At every scene start (but a scene
	with «sicht_bleibt»), checkpoint, scene jump; the button «Normale Sicht» / N at any time."""
	var war := sicht_an()
	if ir_an:
		ir_an = false
		if hud != null:
			hud.farbe("")
		if par != null and is_instance_valid(par):
			par.ir_sichtbar(false)
		_ir_kegel_setzen(false)
	if k3 != null and is_instance_valid(k3) and k3.get("waerme_an") == true and k3.has_method("waerme_schalten"):
		k3.waerme_schalten(false)
	if war:
		_log("sicht_normal")
		if meldung and hud != null:
			hud.toast(T.t("Normale Sicht"), 1.5)


func foto() -> void:
	"""photo mode: the picture of the view (without the HUD) goes to the backpack (user://grossvater/fotos)"""
	if hud == null:
		return
	hud.blitz()
	var img := get_viewport().get_texture().get_image()
	if img != null and not img.is_empty():
		DirAccess.make_dir_recursive_absolute("user://grossvater/fotos")
		fotos += 1
		img.resize(maxi(1, img.get_width() / 2), maxi(1, img.get_height() / 2))
		img.save_jpg("user://grossvater/fotos/k2_%d_%d.jpg" % [int(Time.get_unix_time_from_system()), fotos], 0.85)
	aktion_fertig("foto")
	if k3 != null and k3.has_method("foto"):
		k3.foto()                                            # Kapitel 6: what is in the picture (the animal album, the finds)
		return
	hud.toast(tx("Foto im Rucksack (Tagebuch)"), 2.5)


func schritt_sync() -> void:
	"""after a jump of the figure (tests, screenshots, checkpoints): the step whose goal is nearest ahead becomes the current
	one - the goal line and the compass follow (no films are played)"""
	if szene_i < 0:
		return
	var me: Vector2 = par.tal_von(figur.pos())
	var me_s: float = par.sq(me).x
	var best := [-1, -1]
	var bd := 1.0e9
	for i in range(daten.SZENEN.size()):
		var L: Array = daten.SZENEN[i]["schritte"]
		for j in range(L.size()):
			if not (L[j] as Dictionary).has("ziel"):
				continue
			var p = _bis_ort(str(L[j].get("bis", "")))
			if not (p is Vector3):
				continue
			var t: Vector2 = par.tal_von(p)
			var ds: float = par.sq(t).x - me_s
			var d: float = me.distance_to(t)
			if ds < -1.0 and d > 3.0:
				continue                                      # behind (along the gorge)
			if d < bd:
				bd = d
				best = [i, j]
	if best[0] < 0:
		return
	szene_i = best[0]
	schritt_i = best[1] - 1
	_naechster_schritt()


func filmcheck() -> Array:
	"""every camera shot of every film: subject big enough, in the picture, nothing in front (kit_regie.gd pruef_shot)"""
	var out := []
	for sz in daten.SZENEN:
		var si := 0
		for st in sz["schritte"]:
			si += 1
			if not st.has("film"):
				continue
			for e in st["film"]:
				if str(e.get("k", "")) != "shot":
					continue
				var r: Dictionary = regie.pruef_shot(e)
				if bool(r.get("folge", false)):
					continue
				r["wo"] = "%s/%d t=%.1f %s" % [sz["id"], si, float(e.get("t", 0.0)), str(e.get("art", ""))]
				r.erase("kamera")
				out.append(r)
	return out


func _log(s: String) -> void:
	log_.append([snappedf(uhr, 0.01), s])
	if log_.size() > 60:
		log_.pop_front()


# =======================================================================================================================
# tests / remote control
# =======================================================================================================================
func info() -> Dictionary:
	var o := {"running": running, "phase": phase, "uhr": snappedf(uhr, 0.01), "rolle": rolle, "name": name_, "kinder": kinder,
		"szene": str(daten.SZENEN[szene_i]["id"]) if running and szene_i >= 0 else "", "schritt": schritt_i, "ziel": ziel_text,
		"checkpoint": checkpoint_id, "erledigt": erledigt.keys(), "funde": funde.keys(), "abzeichen": abzeichen.keys(),
		"merker": merker.keys(), "musik": musik_z, "touch": touch_an(), "log": log_.slice(-12), "lite": Quality.lite(),
		"steuer_maggie": steuer_maggie, "maggie_gesteuert": maggie_gesteuert, "maggie_gerufen": _ruf_bis > 0.0, "maggie_sperre": maggie_sperre() if figur != null else "", "fps": fps_log.slice(-10), "time_scale": Engine.time_scale, "k3": k3.info() if k3 != null else {},
		"abschnitt_angebot": abschnitt_angebot, "ueber_i": int(schritt.get("_ueber_i", 0)), "weg": weg.size(),
		"haltung": halt.haltung, "wasser": halt.wasser, "ansicht": ansicht, "stimme": {"datei": _stimme_datei_jetzt, "rest": snappedf(stimme_rest(), 0.01), "warten": _sag_warte.size()}, "haltung_frei": haltung_frei() if running else false}
	if running and figur != null and figur.ok():
		o["figur"] = figur.info()
		o["kamera"] = regie.info()
		o["parcours"] = par.info()
		if hund != null:
			o["maggie"] = hund.kit_info()
	return o


static func control(m, d: Dictionary) -> Dictionary:
	var k = ensure(m)
	match str(d.get("do", "info")):
		"info":
			return {"ok": true, "kit": k.info()}
		"start":
			k.start.call_deferred(d)
			return {"ok": true}
		"startwahl":                                        # tests / screenshots: confirm the start card
			if k._start_karte_offen:
				k.start_gewaehlt.emit()
			return {"ok": true}
		"grossvater":                                       # like the homepage tile: {kapitel: N} starts N, without = the chooser
			k.grossvater.call_deferred(d)
			return {"ok": true, "kapitel": k.kapitel_liste()}
		"kapitel_liste":
			return {"ok": true, "kapitel": k.kapitel_liste(), "held": k.held()}
		"stand":                                            # tests: the saved progress (kit_stand.gd), {weiter: true} = go on
			if bool(d.get("weiter", false)):
				var wo: Dictionary = Stand.weiter_optionen()
				if wo.is_empty():
					return {"ok": false, "error": "nichts zum Weiterspielen"}
				for key in ["kette", "touch", "kinder"]:
					if d.has(key):
						wo[key] = d[key]
				k.grossvater.call_deferred(wo)
			return {"ok": true, "stand": Stand.stand(), "fortschritt": Stand.fortschritt()}
		"waehler":                                          # tests: the chooser's buttons ({wahl: "ganz" | "kapitelN" | "held" | "zu"})
			if not k.waehler_offen():
				return {"ok": false, "error": "kein Kapitelwähler"}
			if d.has("wahl"):
				var b = k._wahl_layer.find_child(str(d["wahl"]), true, false)
				if b is Button:
					(b as Button).pressed.emit()
					return {"ok": true}
				return {"ok": false, "error": "kein Knopf " + str(d["wahl"])}
			var knoepfe: Array = []
			for b in k._wahl_layer.find_children("*", "Button", true, false):
				knoepfe.append(str(b.name))
			return {"ok": true, "knoepfe": knoepfe}
		"weiter":                                           # tests: the end card's «Weiter» / «Zurück zum Menü»
			if str(d.get("was", "weiter")) == "menue":
				k.zum_menue()
			else:
				k.kapitel_weiter()
			return {"ok": true}
		"stop":
			k.stop()
			return {"ok": true}
	if not k.running or k.figur == null:
		return {"ok": false, "error": "Kit läuft nicht"}
	match str(d.get("do", "")):
		"szene":
			var v := str(d.get("value", "1"))
			for i in range(k.daten.SZENEN.size()):
				if str(k.daten.SZENEN[i]["id"]) == v or str(i + 1) == v:
					if k.phase == "film":
						k.regie.film_an = false
						k.regie.balken_ziel = 0.0
						k.regie.zeitlupe_aus()
					k.sicht_normal()                           # (a jump: IR light / thermal picture off, 30.11.)
					k.hud.farbe("ir" if k.ir_an else "")       # (a jump out of the flashback: the colours back)
					for pid in k.personen.keys():
						if is_instance_valid(k.personen[pid]):
							k.personen[pid].queue_free()
					k.personen.clear()
					k._person_ziel.clear()
					k.phase = "spiel"
					k.figur.geh_zu("boden")
					k._wetter_nachholen(i)
					k.szene_starten(i)
					return {"ok": true, "kit": k.info()}
			return {"ok": false, "error": "keine Szene " + v}
		"eingabe":
			var e := {}
			for key in ["mv", "run", "sprung", "aktion", "halten", "ziel"]:
				if d.has(key):
					e[key] = d[key]
			k._test = {"ein": e, "bis": k.uhr + float(d.get("s", 0.5))}
			return {"ok": true}
		"maggie":                                      # 29.11.2026: {"on": bool} Figur ⇄ Maggie (wie die Taste)
			var ok_: bool = k.maggie_wechsel(bool(d.get("on", not k.maggie_gesteuert)))
			return {"ok": ok_, "kit": k.info()}
		"setzen":
			if k.maggie_gesteuert:
				k.maggie_wechsel(false, true)
			if k.steuer_maggie:
				k._maggie_steuern(false)
			if d.has("tal"):
				k.film_hang = false
				k.figur.setzen(k.par.W(k.par.G(float(d["tal"][0]), float(d["tal"][1]))))
			else:
				k.figur_setzen(float(d.get("s", 0.0)), float(d.get("q", 0.0)))
			k.figur.geh_zu("boden")
			if bool(d.get("sync", false)):
				k.schritt_sync()
			if d.has("blick"):
				k.figur.a.heading = float(d["blick"])
				k.figur.a.rotation.y = k.figur.a.heading
			k.regie.hinter_figur()
			return {"ok": true, "kit": k.info()}
		"aktion":
			k.aktion_fertig(str(d.get("id", "")))
			return {"ok": true}
		"haltung":                                         # like the keys: {wunsch: haltung | sitzen | liegen | ansicht} or {setzen: geduckt …}
			if d.has("setzen"):
				k.halt.main = k.main
				k.halt.actor = k.figur.a
				k.halt.figur = k.figur
				if k.haltung_frei():
					Haltung.setzen(k.halt, str(d["setzen"]))
			else:
				k._hw[str(d.get("wunsch", "haltung"))] = true
			return {"ok": true, "haltung": k.halt.haltung, "frei": k.haltung_frei()}
		"abschnitt":                                       # «Zum nächsten Abschnitt springen» (tests: also before 90 s)
			k.abschnitt_springen()
			return {"ok": true, "kit": k.info()}
		"ebene":                                           # tests / pictures (Kapitel 1): a level on / off (the attic)
			k._ebene(str(d.get("id", "")), bool(d.get("an", true)))
			return {"ok": true}
		"lampe":
			k.lampe_schalten(bool(d.get("an", true)))
			return {"ok": true}
		"eintrag":                                         # tests / pictures: one film key now (zeit, ir, wetter, ofen …)
			k.film_eintrag(d.get("e", {}), true)
			return {"ok": true}
		"wahl":                                            # tests: the backpack card (Kapitel 1) answered with these ids
			if k.hud.wahl_offen() and k.hud._wahl_fertig.is_valid():
				k.hud._wahl_panel.queue_free()
				k.hud._wahl_panel = null
				k.hud._wahl_fertig.call(d.get("ids", []))
				return {"ok": true}
			return {"ok": false, "error": "keine Wahl offen"}
		"k3":                                              # tests / pictures: Kapitel 3 (the lock, its state)
			return k.k3.control(d) if k.k3 != null else {"ok": false, "error": "kein Kapitel 3"}
		"frei":                                            # tests: walking only, no steps
			k.test_frei = bool(d.get("on", true))
			return {"ok": true}
		"skip":
			k.ueberspringen()
			return {"ok": true}
		"pause":
			k.pause(bool(d.get("on", true)))
			return {"ok": true}
		"touch":
			k._touch_force = 1 if bool(d.get("on", true)) else 0
			return {"ok": true}
		"kamera":
			if str(d.get("art", "")) == "folge":
				k.regie.zur_folge(0.0)
				if d.has("yaw_off"):
					k.regie.yaw = float(k.figur.a.heading) + float(d["yaw_off"])
					k.regie.drag_t = k.uhr + 100.0
			else:
				k.regie.shot(d)
			return {"ok": true}
		"musik":
			k.musik(str(d.get("z", "explore")))
			return {"ok": true}
		"filmcheck":
			return {"ok": true, "shots": k.filmcheck()}
		"sag":
			k.sag(k.tx(str(d.get("text", ""))), str(d.get("wer", "erzaehler")))
			return {"ok": true}
		"maggie":
			if k.hund == null:
				return {"ok": false, "error": "keine Maggie"}
			match str(d.get("was", "")):
				"riechen":
					k.hund.riechen(k.par.welt(float(d.get("s", 20.0)), float(d.get("q", 0.0))))
				"warnen":
					k.hund.warnen(k.par.welt(float(d.get("s", 20.0)), float(d.get("q", 0.0))))
				"steuern":
					k._maggie_steuern(bool(d.get("on", true)))
			return {"ok": true, "maggie": k.hund.kit_info()}
	return {"ok": false, "error": "unbekannt"}
