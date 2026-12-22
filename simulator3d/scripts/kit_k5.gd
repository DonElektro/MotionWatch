extends Node
## «Die Karte des Grossvaters», Kapitel 5 «Das Versprechen» + Finale «Sonnenaufgang»: die neuen Teile in einer eigenen Datei
## (kit_abenteuer.gd lädt je Kapitel kit_k<n>.gd mit denselben Haken wie kit_k3.gd / kit_k4.gd; kit_figur.gd bleibt):
##   * Nacht mit Sternen und Stirnlampen, später die Dämmerung und der Sonnenaufgang (die Zeit läuft im Film).
##   * Grat im Wind: Böen mit Warnung – geduckt (C / ✚ ↓ / grüner Knopf) oder festhalten (Aktion) ist man sicher, sonst
##     reisst die Böe einen über die Kante: man hängt an einer Hand und zieht sich hoch (kit_figur «haengen»), oder es geht
##     kurz zurück. Kindermodus: die Böen halten von selbst. Die Flanken des Grats sind «Spalt»: wer abrutscht, hält sich fest.
##   * Der Sturm (wie am Anfang von Kapitel 2): an einer Hand – allein kommt man nicht hoch, festhalten, bis Lia zupackt.
##   * Lia geht mit (hinter der Figur auf dem Grat), Maggie folgt; am Steinmann das IR-Licht, Maggie holt das Kartenstück.
##   * Gipfelbox mit dem Brief und Tonis Antwort (Karten), sitzen und warten, der Eintrag, das Foto, Maggies Medaille.
##   * Die Kristallkluft: eine Kammer in einer Felsrippe der Westflanke, zugemauert. Maggie kriecht durch das Loch (man
##     steuert sie), dann öffnen Figur und Lia die Mauer zusammen (Aktion beim «Jetzt!»). Kristalle, die Notiz des {bezug}s,
##     hinten der Gang nach Westen mit Lichtschein und Zugluft (Anfang von Kapitel 6). Abspann.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Schlucht = preload("res://scripts/kit_schlucht.gd")

var kit
var par
var main
var daten
var _layer: CanvasLayer
var _root: Control
var _ziel = null

var nacht := false
var _detail_vorher := -1.0
var _himmel_t := 0.0
var wind_an := false
var sturm := false
var _wind_pt: CPUParticles3D = null
var _blitz_t := 3.0
var boe := {"phase": "ruhe", "t": 0.0, "next": 3.0, "seite": 1.0, "gehalten": false}
var boeen := 0
var gehalten := 0
var weggeweht := 0
var _boe_box: PanelContainer
var _boe_lab: Label
var _boe_bar: ProgressBar
var _rng := RandomNumberGenerator.new()
var schritt5 := {}                           # the flags of the current step (wind, sturm, festhalten, sitzen, mauer)
var _fest_t := 0.0
var _fest_hint := 0.0
var lia_folgt := false
var _karte: PanelContainer = null
var _sa := {}                                # the sunrise: {von, bis, s, t}
var maggie_drin := false
var mauer := {"phase": "", "t": 0.0}         # «Jetzt!»: zaehlen | jetzt
var mauer_offen := false
var kammer = null                           # kit_kammer.gd: the chamber of the cleft (Kapitel 6 builds it too)
var _medaille: Node3D = null
var _abspann: Control = null
var figur_sitzt := false
var startpunkt := {}


func _init(k) -> void:
	kit = k
	process_priority = 1000                                # after bergtal.gd and main: the night sky stays dark
	par = k.par
	main = k.main
	daten = k.daten
	name = "kit_k5"
	_rng.seed = 5205


# =======================================================================================================================
# the set
# =======================================================================================================================
func bauen() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 118
	add_child(_layer)
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = UI.theme()
	_layer.add_child(_root)
	_ui_boe()
	_flanken()
	kammer = preload("res://scripts/kit_kammer.gd").new()
	kammer.bauen(par, main, {"gang_ende": true, "sperre": true, "mauer": true})
	_gipfelbox_bauen()
	_schilder_weg()
	var mauer_d: Dictionary = par.dinge.get("windmauer", {})
	if not mauer_d.is_empty() and mauer_d["node"] != null:
		(mauer_d["node"] as Node3D).visible = true


var _schilder: Array = []


func _schilder_weg() -> void:
	"""the panorama labels of the valley on the summit (names of far peaks) - not in the films of the chapter"""
	if kit.bt == null or kit.bt.tal == null:
		return
	var g: Vector3 = par.welt(133.0, 0.0)
	for l in kit.bt.tal.find_children("*", "Label3D", true, false):
		if (l as Label3D).visible and (l as Node3D).global_position.distance_to(g) < 60.0 and not par.holder.is_ancestor_of(l):
			(l as Label3D).visible = false
			_schilder.append(l)


var _sz_alt := -1


func _szene_zustand() -> void:
	"""at the start of a scene (also after a jump): night / storm / wind as that part of the story needs them"""
	if kit.szene_i == _sz_alt or kit.szene_i < 0:
		return
	_sz_alt = kit.szene_i
	_karte_zeigen([])                                     # (a card of a scene before never stays)
	var sid := str(kit.daten.SZENEN[kit.szene_i]["id"])
	if sid == "s11_schatz" and not mauer_offen:
		_mauer_auf(true)                                  # (a jump into the last scene: the cleft is open)
	var i := ["s01_aufbruch", "s02_wind", "s03_sturm", "s04_hand", "s05_steinmann", "s06_kartenstueck", "s07_gipfel"].find(sid)
	if i >= 0:
		if not nacht:
			nacht_setzen(true)
			if main.hour() > 4.5 or main.hour() < 1.0:
				main.set_hour(3.2 + 0.25 * i)
		if sturm != (sid in ["s03_sturm", "s04_hand", "s05_steinmann"]):
			sturm_setzen(not sturm)
		if not sid in ["s01_aufbruch", "s06_kartenstueck", "s07_gipfel"] and not wind_an:
			wind_setzen(true)
		elif sid in ["s01_aufbruch", "s06_kartenstueck", "s07_gipfel"] and wind_an:
			wind_setzen(false)
	else:
		if nacht:
			nacht_setzen(false)
			_lia_lampe(kit.personen.get("lia", null), false)
			if kit.lampe_an:
				kit.lampe_schalten(false)
		if sturm:
			sturm_setzen(false)
		if wind_an:
			wind_setzen(false)
		if main.hour() < aufgang_stunde() - 1.0 and sid != "s08_licht":
			main.set_hour(aufgang_stunde() + 0.45)
			_himmel()


func _flanken() -> void:
	"""both flanks of the ridge and the two notches count as a gap: slipping off, one grabs the edge (kit_figur.gd)"""
	var sch = par.schlucht
	if sch == null:
		return
	var sv := 4.0
	while sv < 118.0:
		var w: float = sch.grat_breite(sv + 2.0)
		for sd in [-1.0, 1.0]:
			var qc: float = sd * (w + 0.3 + 3.0)
			par.gefahren.append({"id": "flanke", "art": "spalt", "c": par.tal(sv + 2.0, qc), "hs": 2.05, "hq": 3.0})
		sv += 4.0
	for dip in [[39.9, 47.0], [62.6, 67.4]]:
		var m := (float(dip[0]) + float(dip[1])) * 0.5
		par.gefahren.append({"id": "scharte", "art": "spalt", "c": par.tal(m, 0.0), "hs": (float(dip[1]) - float(dip[0])) * 0.5 + 0.1, "hq": 3.0})


func _gipfelbox_bauen() -> void:
	"""the summit box: a small grey metal box on a post beside the cross (the letter lies in it, the summit book too)"""
	var b: Array = daten.GIPFEL["box"]
	var t: Vector2 = par.tal(float(b[0]), float(b[1]))
	var y: float = par._H(t.x, t.y)
	var n: Node3D = par.node(par.holder, Vector3(t.x, y, t.y), -par.rot + 0.4)
	n.name = "kit_gipfelbox"
	par.part(n, par.cylm(0.04, 0.05, 0.75, 6), Vector3(0, 0.37, 0), Color(0.42, 0.42, 0.44), 10.0)
	par.part(n, par.boxm(0.34, 0.22, 0.26), Vector3(0, 0.82, 0), Color(0.55, 0.57, 0.6), 10.0)
	par.part(n, par.boxm(0.36, 0.04, 0.28), Vector3(0, 0.95, 0), Color(0.62, 0.15, 0.12), 10.0)


func kugeln_welt() -> Array:
	return []


# =======================================================================================================================
# night, dawn, sunrise
# =======================================================================================================================
func nacht_setzen(on: bool) -> void:
	nacht = on
	if main.sky_mat != null:
		main.sky_mat.set_shader_parameter("star_vis", 1.0 if on else -1.0)
		main.sky_mat.set_shader_parameter("milky", 0.55 if on else 0.0)
		if on and _detail_vorher < 0.0:
			_detail_vorher = float(main.sky_mat.get_shader_parameter("detail"))
		elif not on and _detail_vorher >= 0.0:
			main.sky_mat.set_shader_parameter("detail", _detail_vorher)
			_detail_vorher = -1.0
	if not on and main.env != null:
		main.env.fog_sky_affect = 0.35
	if on and main.env != null and main.sky_mat != null:
		_nacht_licht(true)


func _nacht_licht(himmel: bool) -> void:
	if himmel:
		_himmel()
	main.sky_mat.set_shader_parameter("star_vis", 1.0)
	main.sky_mat.set_shader_parameter("milky", 0.55)
	main.sky_mat.set_shader_parameter("detail", 1.0)
	main.env.tonemap_exposure = 1.0
	main.env.ambient_light_color = Color(0.34, 0.42, 0.62)
	main.env.ambient_light_energy = 0.32 if not sturm else 0.24
	main.env.fog_density = 0.0025 if not sturm else 0.012
	main.env.fog_light_color = Color(0.05, 0.07, 0.12)
	main.env.fog_aerial_perspective = 0.0
	main.env.fog_sky_affect = 0.1
	if kit.bt != null and kit.bt.get("_fog_k") != null:
		kit.bt._fog_k = 0.0


func _himmel() -> void:
	if not bool(main.get("sim_active")) and main.has_method("_update_sky"):
		_himmel_t = 0.5                                   # (main only updates the sky while the simulation runs)
		main._update_sky()


func _process(dt: float) -> void:
	if not kit.running or main.env == null:
		return
	_himmel_t -= dt
	if not _sa.is_empty():
		_sa["t"] = float(_sa["t"]) + dt
		var f := clampf(float(_sa["t"]) / float(_sa["s"]), 0.0, 1.0)
		main.set_hour(lerpf(float(_sa["von"]), float(_sa["bis"]), smoothstep(0.0, 1.0, f)))
		_himmel_t = 0.0
		if f >= 1.0:
			_sa = {}
	if nacht and main.sky_mat != null:
		_nacht_licht(_himmel_t <= 0.0)
	elif _himmel_t <= 0.0:
		_himmel()
	if _wind_pt != null and is_instance_valid(_wind_pt) and main.view_cam != null:
		_wind_pt.global_position = main.view_cam.global_position + Vector3(0, 1.0, 0) - _wind_richtung() * 9.0
	if sturm and kit.phase in ["spiel", "film"]:
		_blitz_t -= dt
		if _blitz_t <= 0.0:
			_blitz_t = _rng.randf_range(3.5, 7.0)
			if not (main.has_method("motion_reduced") and main.motion_reduced()):
				kit.hud.blitz()
			kit.ton("donner")


func _wind_richtung() -> Vector3:
	"""the wind blows from the west (−q) to the east (world direction)"""
	var a: Vector3 = par.welt(80.0, -1.0)
	var b: Vector3 = par.welt(80.0, 1.0)
	var d := b - a
	d.y = 0.0
	return d.normalized()


func wind_setzen(on: bool) -> void:
	wind_an = on
	if on and _wind_pt == null:
		_wind_pt = CPUParticles3D.new()
		_wind_pt.name = "kit_k5_wind"
		_wind_pt.amount = 70 if par.lite else 160
		_wind_pt.lifetime = 1.1
		_wind_pt.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		_wind_pt.emission_box_extents = Vector3(9.0, 3.0, 9.0)
		_wind_pt.direction = _wind_richtung() + Vector3(0, -0.05, 0)
		_wind_pt.spread = 4.0
		_wind_pt.gravity = Vector3.ZERO
		_wind_pt.initial_velocity_min = 14.0
		_wind_pt.initial_velocity_max = 20.0
		_wind_pt.particle_flag_align_y = true
		_wind_pt.local_coords = false
		var bm := BoxMesh.new()
		bm.size = Vector3(0.012, 0.55, 0.012)
		var mt := StandardMaterial3D.new()
		mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mt.albedo_color = Color(0.85, 0.9, 1.0, 0.28)
		bm.material = mt
		_wind_pt.mesh = bm
		main.add_child(_wind_pt)
	if _wind_pt != null:
		_wind_pt.emitting = on


func sturm_setzen(on: bool) -> void:
	sturm = on
	main.weather = "rain" if on else "clear"
	if on:
		wind_setzen(true)
		_blitz_t = 0.4
	if _wind_pt != null:
		_wind_pt.speed_scale = 1.4 if on else 1.0


# =======================================================================================================================
# hooks from kit_abenteuer.gd
# =======================================================================================================================
func schritt_start(st: Dictionary) -> void:
	schritt5 = {"wind": bool(st.get("wind", false)), "sturm": bool(st.get("sturm", false)), "festhalten": bool(st.get("festhalten", false)),
		"sitzen": bool(st.get("sitzen", false)), "mauer": bool(st.get("mauer", false))}
	boe = {"phase": "ruhe", "t": 0.0, "next": 2.5, "seite": 1.0, "gehalten": false}
	_fest_t = 0.0
	_fest_hint = 0.0
	mauer = {"phase": "", "t": 0.0}
	if bool(schritt5["wind"]):
		wind_setzen(true)
	lia_folgt = true
	if str(st.get("bis", "")) == "aktion:maggie_k5" and kit.hund != null:
		maggie_drin = false
		kit._maggie_steuern(true)


func ziel():
	return _ziel


func abschnitt_fertig(id: String) -> bool:
	"""«Zum nächsten Abschnitt springen» (22.12.2026): the puzzle really ends - true = done here"""
	if id == "mauer":
		_mauer_geschafft()
		return true
	return false


func tick(dt: float, ein: Dictionary) -> Dictionary:
	if not kit.running or kit.phase in ["pause", "laden"]:
		return ein
	_ziel = null
	_szene_zustand()
	var akt := bool(ein.get("aktion", false))
	var sid := str(kit.daten.SZENEN[kit.szene_i]["id"]) if kit.szene_i >= 0 else ""
	if kit.phase == "spiel" and not kit.schritt.is_empty() and kit.schritt.has("ziel"):
		if bool(schritt5.get("wind", false)):
			_boe_tick(dt, akt)
		else:
			_ui_boe_zeigen(false)
		if bool(schritt5.get("festhalten", false)):
			_festhalten_tick(dt)
		if bool(schritt5.get("sitzen", false)):
			ein = _sitzen_tick(dt, ein)
		if bool(schritt5.get("mauer", false)):
			ein = _mauer_tick(dt, ein)
	else:
		_ui_boe_zeigen(false)
	if figur_sitzt and kit.phase == "spiel":
		_figur_sitzen(false)
	if lia_folgt and kit.phase == "spiel" and not sid in ["s08_licht", "s09_sonnenaufgang", "s11_schatz"]:
		_lia_folgen()
	if _karte != null and kit.phase != "film":
		_karte_zeigen([])
	if not _sa.is_empty() and kit.phase != "film":     # (the film was skipped: the sun is up at once)
		main.set_hour(float(_sa["bis"]))
		_sa = {}
		_himmel()                                         # the sky at once (02.12.2026: up to 0.5 s the light of the dawn stayed, 0.01)
	return ein


func kein_marker() -> bool:
	return false


# ---- the gusts --------------------------------------------------------------------------------------------------------
func _geschuetzt() -> bool:
	return kit.kinder or bool(boe.get("gehalten", false)) or str(kit.halt.haltung) in ["geduckt", "kriechen", "sitzen", "liegen"]


func _boe_tick(dt: float, akt: bool) -> void:
	var W: Dictionary = daten.WIND
	var st := bool(schritt5.get("sturm", false))
	boe["t"] = float(boe["t"]) + dt
	match str(boe["phase"]):
		"ruhe":
			if float(boe["t"]) > float(boe["next"]) and kit.figur.zustand == "boden":
				boe["phase"] = "warn"
				boe["t"] = 0.0
				boe["seite"] = -1.0 if _rng.randf() < 0.5 else 1.0
				boe["gehalten"] = false
				kit.ton("wind")
		"warn":
			if akt and float(boe["t"]) > 0.5:
				boe["gehalten"] = true
				kit.figur.a.aktion("heben", 1.2)
			if float(boe["t"]) > float(W["warn"]):
				boe["phase"] = "boe"
				boe["t"] = 0.0
				kit.regie.schuetteln(0.35)
		"boe":
			if akt and float(boe["t"]) < 0.35:
				boe["gehalten"] = true
				kit.figur.a.aktion("heben", 1.0)
			if float(boe["t"]) > 0.35 and not bool(boe.get("_ent", false)):
				boe["_ent"] = true
				boeen += 1
				if _geschuetzt() or kit.figur.zustand != "boden":
					gehalten += 1
				else:
					_weggeweht(float(boe["seite"]))
			if float(boe["t"]) > float(W["boe"]):
				var r: Array = W["sturm_ruhe"] if st else W["ruhe"]
				boe = {"phase": "ruhe", "t": 0.0, "next": _rng.randf_range(float(r[0]), float(r[1])), "seite": 1.0, "gehalten": false}
	_ui_boe_zeigen(true)


func _weggeweht(seite: float) -> void:
	"""the gust takes the figure over the edge of the crest: it hangs there by its hands (pull up, or back to the checkpoint)"""
	weggeweht += 1
	kit.merke("weggeweht")
	var sq: Vector2 = par.sq_von(kit.figur.pos())
	var sch = par.schlucht
	var w: float = sch.grat_breite(sq.x) if sch != null else 1.0
	var rand_q := seite * (w + 0.05)
	var g: Vector3 = par.welt(sq.x, rand_q)
	var auf: Vector3 = par.welt(sq.x, seite * maxf(w - 0.7, 0.0))
	kit.figur._haengen_start(g, auf, "rand")
	kit.sag(kit.tx("Die Böe hat dich erwischt! Zieh dich hoch (Springen tippen)!"), "lia")


func _ui_boe() -> void:
	_boe_box = PanelContainer.new()
	_boe_box.add_theme_stylebox_override("panel", UI.box(Color(0.05, 0.07, 0.1, 0.86), Color(0.55, 0.85, 1.0, 0.7), 12, 10, 1))
	_boe_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var v := VBoxContainer.new()
	_boe_box.add_child(v)
	_boe_lab = Label.new()
	_boe_lab.add_theme_font_size_override("font_size", 20)
	_boe_lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boe_lab.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_boe_lab.custom_minimum_size = Vector2(300, 0)
	v.add_child(_boe_lab)
	_boe_bar = ProgressBar.new()
	_boe_bar.min_value = 0.0
	_boe_bar.max_value = 1.0
	_boe_bar.show_percentage = false
	_boe_bar.custom_minimum_size = Vector2(300, 14)
	v.add_child(_boe_bar)
	_root.add_child(_boe_box)
	_boe_box.visible = false


func _ui_boe_zeigen(an: bool) -> void:
	if _boe_box == null:
		return
	var ph := str(boe.get("phase", "ruhe"))
	_boe_box.visible = an and ph in ["warn", "boe"]
	if not _boe_box.visible:
		return
	var links := float(boe.get("seite", 1.0)) > 0.0
	if ph == "warn":
		_boe_lab.text = (T.t("Böe von links!") if links else T.t("Böe von rechts!")) + "  " + T.t("Ducken (C) oder festhalten (Aktion)")
		_boe_bar.value = clampf(float(boe["t"]) / float(daten.WIND["warn"]), 0.0, 1.0)
		_boe_bar.modulate = Color(0.55, 1.0, 0.55) if _geschuetzt() else Color(1.0, 0.85, 0.4)
	else:
		_boe_lab.text = T.t("Gehalten!") if _geschuetzt() else T.t("Die Böe!")
		_boe_bar.value = 1.0
		_boe_bar.modulate = Color(0.55, 1.0, 0.55) if _geschuetzt() else Color(1.0, 0.45, 0.35)
	var vs: Vector2 = _boe_box.get_viewport().get_visible_rect().size
	_boe_box.reset_size()
	_boe_box.position = Vector2((vs.x - _boe_box.size.x) * 0.5, vs.y * 0.16)


# ---- the storm: holding on until Lia comes -------------------------------------------------------------------------------
func _festhalten_tick(dt: float) -> void:
	var f = kit.figur
	if f.zustand != "haengen":
		if not kit.erledigt.has("festhalten") and f.zustand == "boden":
			kit.aktion_fertig("festhalten")              # (after a jump in the tests: nothing to hold)
		return
	f.hoch = minf(float(f.hoch), 0.72)                    # alone one cannot pull up in the storm
	if float(f.hoch) > 0.3 or kit.kinder:
		_fest_t += dt
		_fest_hint = 0.0
	else:
		_fest_hint += dt
		if _fest_hint > 6.0:
			_fest_hint = -20.0
			kit.sag(kit.tx("Tippen! Immer wieder Springen / Greifen – nicht loslassen!"), "blinki")
	if _fest_t > (1.2 if kit.kinder else 2.6):
		kit.aktion_fertig("festhalten")


# ---- sitting beside Lia --------------------------------------------------------------------------------------------------
func _sitz_nah() -> bool:
	var g: Array = daten.GIPFEL["sitz"]
	return par.sq_von(kit.figur.pos()).distance_to(Vector2(float(g[0]), float(g[1]))) < 3.0


func _sitzen_tick(_dt: float, ein: Dictionary) -> Dictionary:
	"""«Setz dich zu Lia»: sitting (X / ✚ ←) beside her counts - and «Aktion» beside her sits down too (22.12.2026: with
	touch there is no button for sitting, the step was a dead end on the phone / iPad)"""
	if kit.erledigt.has("sitzen"):
		return ein
	var g: Array = daten.GIPFEL["sitz"]
	var nah := _sitz_nah()
	if nah and bool(ein.get("aktion", false)) and str(kit.figur.zustand) == "boden":
		kit._hw["sitzen"] = true                             # (she sits down as with the key; the film follows)
		kit.aktion_fertig("sitzen")
		ein = ein.duplicate()
		ein["aktion"] = false                                # (no other action of the place at the same press)
		return ein
	if str(kit.halt.haltung) == "sitzen" and nah:
		kit.aktion_fertig("sitzen")
	_ziel = kit.punkt_auf(float(g[0]), float(g[1]))
	return ein


func prompt() -> String:
	"""kit_hud.gd: what «Aktion» does here when the figure itself has no action (beside Lia: sit down)"""
	if kit.phase == "spiel" and bool(schritt5.get("sitzen", false)) and not kit.erledigt.has("sitzen") and _sitz_nah():
		return "Hinsetzen"
	return ""


func _figur_sitzen(on: bool) -> void:
	"""a film: the figure sits beside Lia (the posture of the game is off in films)"""
	figur_sitzt = on
	var a = kit.figur.a
	if on:                                                # sat down in the game: the film takes over (else the posture of the
		kit._hw = {}                                      # game stood her up again one frame later)
		kit.halt.haltung = "stehen"
		kit.halt.sitz = {}
		a.ctl_posture = 0
	a.ctl_sit = on
	a.sit_seat = 0.0
	a.idle_kind = "sit" if on else ""
	a.idle_until = a.now_s() + (1.0e6 if on else 0.0)


# ---- Lia walks along ----------------------------------------------------------------------------------------------------
func _lia(sv := 0.0, qv := 0.0):
	var a = kit.personen.get("lia", null)
	if a == null or not is_instance_valid(a):
		var d: Dictionary = (daten.LIA as Dictionary).duplicate(true)
		d["s"] = sv
		d["q"] = qv
		d["blick"] = [sv + 1.0, qv]
		kit._person("lia", d)
		a = kit.personen.get("lia", null)
		if a != null:
			_lia_lampe(a, nacht)
	return a


func _lia_lampe(a, on: bool) -> void:
	"""her headlamp (par.actor takes the lamps of the puppets away - Lia gets hers back)"""
	if a == null or not is_instance_valid(a):
		return
	if on and a.lamp == null:
		a.add_lamp("head")
	if a.lamp != null:
		(a.lamp as SpotLight3D).light_energy = 1.6 if on else 0.0
		(a.lamp as SpotLight3D).visible = on
		if a.lamp_mat != null:
			a.lamp_mat.emission_energy_multiplier = 16.0 if on else 0.0


func _lia_folgen() -> void:
	if kit.figur == null or not kit.figur.ok():
		return
	var fs: Vector2 = par.sq_von(kit.figur.pos())
	var a = kit.personen.get("lia", null)
	if a == null or not is_instance_valid(a):
		a = _lia(fs.x - 2.8, 0.0)
	if a == null:
		return
	var ls: Vector2 = par.sq_von((a as Node3D).global_position)
	var zs := fs.x - 2.8
	var zq := 0.0 if fs.x < 124.0 else fs.y + 1.6
	if fs.x > 140.0:
		zs = fs.x - 1.8
		zq = fs.y + 1.4
	if ls.distance_to(Vector2(zs, zq)) > 9.0:            # far behind (a jump, the notches): she catches up out of the picture
		var w: Vector3 = par.welt(zs, zq)
		par.place(a, par.VL(Vector3(w.x, main.ground_y(w.x, w.z), w.z)), true)
		kit._person_ziel.erase("lia")
	elif ls.distance_to(Vector2(zs, zq)) > 1.4:
		kit._person_ziel["lia"] = par.welt(zs, zq)


# ---- steering Maggie through the hole in the wall --------------------------------------------------------------------------
func maggie_ziel():
	var e: Dictionary = daten.KAMMER["eingang"]
	var hp: Vector3 = kit.hund.welt()
	var hs: Vector2 = par.sq_von(hp)
	if hs.y > float(e["q"]) + 1.3:
		return par.welt(float(e["s"]), float(e["q"]) + 1.3, 0.3)       # first the hole …
	return par.welt(float(e["s"]), float(e["q"]) - 1.4, 0.3)           # … then inside


func maggie_boden(von: Vector2, nach: Vector2, _y_jetzt := -1.0e9):
	"""where Maggie may go while one steers her: in front of the chamber, through the hole at the bottom of the wall, inside"""
	var K: Dictionary = daten.KAMMER
	var e: Dictionary = K["eingang"]
	var sqn: Vector2 = par.sq(nach)
	var es := float(e["s"])
	var q1 := float(K["c"][1]) + float(K["lq"])
	if sqn.x < es - 5.0 or sqn.x > es + 5.0 or sqn.y > q1 + 12.0 or sqn.y < float(K["c"][1]) - float(K["lq"]) + 0.3:
		return false
	if sqn.y < q1 + float(K["wand"]) + 0.15:              # the east wall and inside
		if sqn.y > q1 - 0.2 and absf(sqn.x - es) > 0.3:
			return false                                  # only through the hole
		if sqn.y <= q1 - 0.2 and absf(sqn.x - float(K["c"][0])) > float(K["ls"]) - 0.2:
			return false
	return null


func maggie_ziel_pruefen(_fertig := false) -> void:
	if kit.hund == null or kit.erledigt.has("maggie_k5"):
		return
	var e: Dictionary = daten.KAMMER["eingang"]
	var hs: Vector2 = par.sq_von(kit.hund.welt())
	if hs.y < float(e["q"]) - 0.9:
		maggie_drin = true
		kit.hund.bellen(kit.hund.ppos(kit.hund.hund), 3)
		kit._maggie_steuern(false)
		kit.hund.modus = "warten"
		kit.aktion_fertig("maggie_k5")


# ---- opening the wall together -----------------------------------------------------------------------------------------
func _mauer_tick(dt: float, ein: Dictionary) -> Dictionary:
	if str(mauer["phase"]) == "":
		return ein
	mauer["t"] = float(mauer["t"]) + dt
	var t := float(mauer["t"])
	match str(mauer["phase"]):
		"zaehlen":
			var n := int(mauer.get("n", 0))
			if t > 0.8 * (n + 1) and n < 3:
				mauer["n"] = n + 1
				kit.sag(kit.tx(["Eins …", "Zwei …", "Drei …"][n]), "lia")
			if t > 3.2:
				mauer["phase"] = "fenster"
				mauer["t"] = 0.0
				kit.sag(kit.tx("Jetzt!"), "lia")
				if kit.kinder:
					_mauer_geschafft()
		"fenster":
			if bool(ein.get("aktion", false)):
				_mauer_geschafft()
				ein = ein.duplicate()
				ein["aktion"] = false
			elif t > 1.1:
				mauer["phase"] = ""
				kit.sag(kit.tx("Zu spät – nochmal. Aktion, und dann genau beim «Jetzt!»."), "lia")
	if str(mauer["phase"]) != "":
		ein = ein.duplicate()
		ein["aktion"] = false                             # (the count is not a context action)
		ein["mv"] = Vector2.ZERO
	return ein


func _mauer_geschafft() -> void:
	mauer["phase"] = "fertig"
	kit.figur.a.aktion("heben", 1.4)
	var a = kit.personen.get("lia", null)
	if a != null and is_instance_valid(a):
		a.aktion("heben", 1.4)
	kit.erledigt["mauer"] = true
	par.erledigt["mauer"] = true


const AKT_SCHRITT := {"ir5": "aktion:ir5", "eintrag": "aktion:eintrag", "such5": "fund:kartenstueck", "mauer": "aktion:mauer"}


func aktion(art: String, ak: Dictionary) -> void:
	var id := str(ak.get("id", ""))
	var bis := str(kit.schritt.get("bis", ""))
	if AKT_SCHRITT.has(art) and str(AKT_SCHRITT[art]) != bis:
		kit.erledigt.erase(id)                            # not this one now: an action of the chapter in reach that fits the step
		par.erledigt.erase(id)
		var v: Vector2 = par.tal_von(kit.figur.pos())
		for a2 in par.aktionen:
			var art2 := str(a2["art"])
			if v.distance_to(a2["p"]) >= float(a2["r"]):
				continue
			if art2 != art and str(AKT_SCHRITT.get(art2, "")) == bis:
				aktion(art2, a2)
				return
			if art2 == "fund" and bis == "fund:" + str(a2["d"].get("ding", "")):
				kit.fund(str(a2["d"]["ding"]))             # (a find of the step close by - the kit's own action)
				return
		return
	match art:
		"ir5":
			if bis != "aktion:ir5":
				kit.erledigt.erase(id)
				par.erledigt.erase(id)
				return
			ir_setzen(true)
		"such5":                                         # «Maggie, such!» - only once the mark is found
			kit.erledigt.erase(id)
			par.erledigt.erase(id)
			if bis == "fund:kartenstueck" and not kit.funde.has("kartenstueck"):
				kit._maggie_holt(ak["d"])
		"eintrag":
			if bis != "aktion:eintrag":
				kit.erledigt.erase(id)
				par.erledigt.erase(id)
				return
			kit.figur.a.aktion("aufheben", 1.2)
		"mauer":
			kit.erledigt.erase(id)                        # done only at «Jetzt!»
			par.erledigt.erase(id)
			if bis == "aktion:mauer" and str(mauer["phase"]) in ["", "fertig"] and not mauer_offen:
				mauer = {"phase": "zaehlen", "t": 0.0, "n": 0}
				var lia = _lia(150.4, -15.6)
				var w: Vector3 = par.welt(150.6, -16.1)
				par.place(lia, par.VL(Vector3(w.x, main.ground_y(w.x, w.z), w.z)), true)
				par.face(lia, par.welt(150.0, -18.0) - w)
				kit._person_ziel.erase("lia")


func ir_setzen(on: bool) -> void:
	"""MoveEye's infrared light from the backpack: the screen in the IR look, the marks of the {bezug} show"""
	kit.ir_an = on
	kit.hud.farbe("ir" if on else "")
	par.ir_sichtbar(on)
	if on:
		kit.sag(kit.tx("MoveEye: IR-Licht an."), "blinki")


# ---- the cards: the letter, Toni's answer, the entry, the note in the cleft ----------------------------------------------
func _karte_zeigen(zeilen: Array, titel := "") -> void:
	if _karte != null:
		_karte.queue_free()
		_karte = null
	if zeilen.is_empty():
		return
	_karte = PanelContainer.new()
	_karte.add_theme_stylebox_override("panel", UI.box(Color(0.92, 0.88, 0.76, 0.97), Color(0.45, 0.3, 0.18, 0.9), 8, 22, 2))
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_karte.add_child(v)
	var vs: Vector2 = _layer.get_viewport().get_visible_rect().size
	var breite := minf(460.0, vs.x - 48.0)
	if titel != "":
		var lt := Label.new()
		lt.text = titel
		lt.add_theme_font_size_override("font_size", 21)
		lt.add_theme_color_override("font_color", Color(0.3, 0.18, 0.1))
		v.add_child(lt)
	for z in zeilen:
		var l := Label.new()
		l.text = str(z)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(breite, 0)
		l.add_theme_font_size_override("font_size", 18)
		l.add_theme_color_override("font_color", Color(0.25, 0.16, 0.1))
		v.add_child(l)
	_root.add_child(_karte)
	_karte.reset_size()
	_karte.position = Vector2(maxf(8.0, vs.x - _karte.size.x - maxf(16.0, vs.x * 0.03)), vs.y * 0.1)


func _texte(L: Array) -> Array:
	var o: Array = []
	for z in L:
		o.append(kit.tx(str(z)))
	return o


func eintrag_text() -> String:
	return "G+T %s.  L+%s %s." % [str(daten.bezug(kit.rolle)["jahr_kurz"]), kit.name_, Time.get_date_string_from_system().right(2)]


# =======================================================================================================================
# film keys
# =======================================================================================================================
func film(e: Dictionary, sprung: bool) -> void:
	match str(e.get("k", "")):
		"nacht":
			nacht_setzen(bool(e.get("an", true)))
		"lampe5":
			if bool(e.get("an", true)) != kit.lampe_an:
				kit.lampe_schalten(bool(e.get("an", true)))
		"person_k5":
			var a = kit.personen.get(str(e["id"]), null)
			if a == null or not is_instance_valid(a):
				a = _lia(float(e["s"]), float(e["q"]))
			var w: Vector3 = par.welt(float(e["s"]), float(e["q"]))
			par.place(a, par.VL(Vector3(w.x, main.ground_y(w.x, w.z), w.z)), true)
			if e.has("blick"):
				par.face(a, par.welt(float(e["blick"][0]), float(e["blick"][1])) - w)
			kit._person_ziel.erase(str(e["id"]))
			a.idle_kind = ""
			a.idle_until = 0.0
		"wind5":
			wind_setzen(bool(e.get("an", true)))
		"sturm5":
			sturm_setzen(bool(e.get("an", true)))
		"blitz5":
			if not sprung:
				kit.hud.blitz()
				kit.ton("donner")
		"lia_kniet":
			var a2 = _lia(72.4, 0.55)
			a2.aktion("aufheben", 3.2)
		"hochziehen5":
			kit.film_hang = false
			kit.figur.setzen(par.welt(float(e["s"]), float(e["q"])), par.yaw_achse())
			kit.figur.geh_zu("film")
			var a3 = kit.personen.get("lia", null)
			if a3 != null and is_instance_valid(a3):
				a3.aktion("heben", 1.4)
			kit.merke("lia_packt_zu")
		"schutz5":
			var sc: Array = daten.STEINMANN["schutz"]
			kit.figur.setzen(par.welt(float(sc[0]), float(sc[1])))
			var a4 = _lia(80.0, 0.9)
			var w4: Vector3 = par.welt(80.0, 0.9)
			par.place(a4, par.VL(Vector3(w4.x, main.ground_y(w4.x, w4.z), w4.z)), true)
			sturm_setzen(true)
		"ir5":
			ir_setzen(bool(e.get("an", false)))
		"brief_zeigen":
			match str(e.get("was", "")):
				"brief":
					_karte_zeigen(_texte(daten.BRIEF), kit.tx("Gipfelbox · {jahr}"))
				"antwort":
					_karte_zeigen(_texte(daten.ANTWORT), kit.tx("Für G."))
				_:
					_karte_zeigen([])
		"eintrag_zeigen":
			if bool(e.get("an", true)):
				_karte_zeigen([kit.tx("«Sturm. Allein. Ich warte auf Toni.» – G., {jahr}"), eintrag_text()], kit.tx("Gipfelbuch Tschingelspitz"))
			else:
				_karte_zeigen([])
		"notiz_zeigen":
			if bool(e.get("an", true)):
				_karte_zeigen(_texte(daten.NOTIZ), kit.tx("Eine Blechdose zwischen den Kristallen"))
			else:
				_karte_zeigen([])
		"daemmerung5":
			nacht_setzen(false)
			_lia_lampe(kit.personen.get("lia", null), false)
			sturm_setzen(false)
			wind_setzen(false)
			if kit.lampe_an:
				kit.lampe_schalten(false)
			main.set_hour(aufgang_stunde() + float(e.get("vor", -0.7)))
			_himmel()
		"lia_sitzt":
			var a5 = kit.personen.get("lia", null)
			if a5 != null and is_instance_valid(a5):
				a5.sit_seat = 0.0
				a5.idle_kind = "sit"
				a5.idle_until = a5.now_s() + 1.0e6
				lia_folgt = false
		"figur_sitzt":
			if e.has("s"):                                 # at the place beside Lia, looking east
				kit.figur.setzen(par.welt(float(e["s"]), float(e["q"])))
			if e.has("blick"):
				var bv: Vector3 = par.welt(float(e["blick"][0]), float(e["blick"][1])) - kit.figur.pos()
				kit.figur.a.heading = atan2(-bv.x, -bv.z)
				kit.figur.a.rotation.y = kit.figur.a.heading
			_figur_sitzen(bool(e.get("an", true)))
		"sonnenaufgang5":
			var h0 := aufgang_stunde()
			if sprung:
				main.set_hour(h0 + float(e["bis"]))
				_sa = {}
				_himmel()
			else:
				_sa = {"von": h0 + float(e["von"]), "bis": h0 + float(e["bis"]), "s": float(e.get("s", 10.0)), "t": 0.0}
			nacht_setzen(false)
		"startpunkt5":
			_startpunkt()
		"medaille5":
			_medaille_setzen()
		"maggie_zurueck5":
			if kit.hund != null:
				kit.hund.setzen_welt(par.welt(148.6, -14.6))
				kit.hund.modus = "folgen"
		"mauer_auf5":
			_mauer_auf(sprung)
		"gang_licht5":
			kammer.gang_licht(bool(e.get("an", true)))
		"maggie_gang5":
			if kit.hund != null:
				var g: Dictionary = daten.KAMMER["gang"]
				var wg: Vector3 = par.welt(float(g["s"]), float(g["q"]) + 0.7)
				kit.hund.modus = "folgen"
				if sprung:
					kit.hund.setzen_welt(wg)
					kit.hund.modus = "warten"
				else:
					kit.hund._aktion([{"t": "walk", "p": kit.hund.VL(wg) * Vector3(1, 0, 1), "spd": 1.6}, {"t": "idle", "k": "sniff", "s": 3.0}, {"t": "bark", "n": 1}])
		"abspann5":
			if not sprung:
				_abspann_zeigen()


func aufgang_stunde() -> float:
	"""the hour of the sunrise on the clock of main for its date (main.sun_pos: NOAA) - the sun 2° over the horizon;
	the date is the story's summer day (kit_abenteuer.STORY_DATUM, main.story_datum; 02.12.2026 - before: the real date, and in
	December the sun stood behind the mountain after rising), without the kit main's date"""
	var h := 3.0
	while h < 10.0:
		if _el_bei(h) > 2.0:
			return h
		h += 0.05
	return 6.0


func _el_bei(h: float) -> float:
	"""the sun's elevation at the hour h (the formula of main.sun_pos for main's date and place)"""
	var la: float = main.ort_lat if float(main.ort_lat) != 0.0 else 46.8
	var lo: float = main.ort_lon if float(main.ort_lon) != 0.0 else 8.2
	var doy: int = main.day_of_year()
	var tz := 2.0 if doy >= 88 and doy < 300 else 1.0
	var hu := h - tz
	var g := TAU / 365.0 * (doy - 1 + (hu - 12.0) / 24.0)
	var eqt := 229.18 * (0.000075 + 0.001868 * cos(g) - 0.032077 * sin(g) - 0.014615 * cos(2 * g) - 0.040849 * sin(2 * g))
	var decl := 0.006918 - 0.399912 * cos(g) + 0.070257 * sin(g) - 0.006758 * cos(2 * g) + 0.000907 * sin(2 * g) - 0.002697 * cos(3 * g) + 0.00148 * sin(3 * g)
	var tst := hu * 60.0 + eqt + 4.0 * lo
	var ha := deg_to_rad(tst / 4.0 - 180.0)
	var phi := deg_to_rad(la)
	var cz := sin(phi) * sin(decl) + cos(phi) * cos(decl) * cos(ha)
	return 90.0 - rad_to_deg(acos(clampf(cz, -1.0, 1.0)))


func _startpunkt() -> void:
	"""Frei erkunden: the summit at sunrise (only after the story; the place is the real summit of the valley)"""
	var g: Array = daten.GIPFEL["sitz"]
	var w: Vector3 = par.welt(float(g[0]), float(g[1]))
	startpunkt = {"x": w.x, "z": w.z}
	if main.get("explore") != null and main.explore != null and main.explore.has_method("startpunkt_melden"):
		main.explore.startpunkt_melden("grossvater_grat", T.t("Grat beim Sonnenaufgang"), "bergtal", w, par.yaw_achse())


func _medaille_setzen() -> void:
	"""Toni's old mountain guide medal on Maggie's collar"""
	if kit.hund == null or kit.hund.hund == null or not is_instance_valid(kit.hund.hund):
		return
	if _medaille != null and is_instance_valid(_medaille):
		return
	_medaille = Node3D.new()
	_medaille.name = "kit_medaille"
	kit.hund.hund.add_child(_medaille)
	_medaille.position = Vector3(0, 0.3, -0.24)
	var band := MeshInstance3D.new()
	band.mesh = par.boxm(0.05, 0.08, 0.01)
	band.material_override = par.m.mat(Color(0.75, 0.12, 0.1))
	_medaille.add_child(band)
	band.position = Vector3(0, 0.03, 0)
	var scheibe := MeshInstance3D.new()
	scheibe.mesh = par.cylm(0.04, 0.04, 0.012, 14)
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.95, 0.75, 0.25)
	gm.metallic = 0.85
	gm.roughness = 0.3
	gm.emission_enabled = true
	gm.emission = Color(0.6, 0.4, 0.1)
	gm.emission_energy_multiplier = 0.3
	scheibe.material_override = gm
	_medaille.add_child(scheibe)
	scheibe.rotation.x = PI * 0.5
	scheibe.position = Vector3(0, -0.03, -0.01)
	kit.ton("abzeichen")


func _mauer_auf(sprung: bool) -> void:
	"""the stones of the seal fall aside; the deck goes; the first sun shines in, the crystals light up"""
	if mauer_offen:
		return
	mauer_offen = true
	par.deck_weg("mauer_deck")
	for st in kammer._mauer_steine:
		if not is_instance_valid(st):
			continue
		var n: Node3D = st
		if sprung:
			n.visible = false
			continue
		var tw := n.create_tween()
		var ziel := n.position + Vector3(_rng.randf_range(-0.8, 0.8), 0.0, _rng.randf_range(-0.8, 0.8)) + _wind_richtung() * _rng.randf_range(0.6, 1.6)
		ziel.y = float(daten.KAMMER["boden"]) + 0.12
		tw.tween_interval(_rng.randf_range(0.0, 0.5))
		tw.tween_property(n, "position", ziel, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(n, "rotation:x", _rng.randf_range(-1.2, 1.2), 0.6)
		tw.tween_callback(func(): n.scale = Vector3(0.7, 0.7, 0.7))
	if not sprung:
		kit.ton("einsturz")
		kit.regie.schuetteln(0.3)
	kammer._sonne_licht.light_energy = 3.2
	(kammer._kristalle[1] as StandardMaterial3D).emission = Color(1.0, 0.78, 0.45)
	(kammer._kristalle[1] as StandardMaterial3D).emission_energy_multiplier = 0.9
	(kammer._kristalle[2] as OmniLight3D).light_energy = 0.9
	(kammer._kristalle[2] as OmniLight3D).light_color = Color(1.0, 0.85, 0.6)




func _abspann_zeigen() -> void:
	"""the credits: white lines rising slowly over a dark band, then the end card"""
	if _abspann != null:
		_abspann.queue_free()
	_abspann = Control.new()
	_abspann.name = "kit_abspann"
	_abspann.set_anchors_preset(Control.PRESET_FULL_RECT)
	_abspann.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_abspann)
	var bg := ColorRect.new()
	bg.color = Color(0, 0, 0, 0.0)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_abspann.add_child(bg)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 22)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_abspann.add_child(v)
	var vs: Vector2 = _layer.get_viewport().get_visible_rect().size
	var i := 0
	for z in daten.ABSPANN:
		var l := Label.new()
		l.text = kit.tx(str(z))
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size = Vector2(minf(vs.x - 40.0, 620.0), 0)
		l.add_theme_font_size_override("font_size", 30 if i == 0 else 20)
		l.add_theme_color_override("font_color", Color(1, 0.9, 0.7) if i == 0 else Color(0.95, 0.96, 0.98))
		l.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		l.add_theme_constant_override("outline_size", 6)
		v.add_child(l)
		i += 1
	v.reset_size()
	v.position = Vector2((vs.x - v.size.x) * 0.5, vs.y + 10.0)
	var tw := _abspann.create_tween()
	tw.tween_property(bg, "color", Color(0, 0, 0, 0.55), 1.5)
	tw.parallel().tween_property(v, "position:y", -v.size.y - 20.0, 14.0)
	tw.tween_property(bg, "color", Color(0, 0, 0, 0.0), 0.6)
	tw.tween_callback(func(): if is_instance_valid(_abspann): _abspann.visible = false)


func control(d: Dictionary) -> Dictionary:
	match str(d.get("was", "info")):
		"boe":                                           # tests: a gust now
			boe = {"phase": "warn", "t": float(daten.WIND["warn"]) - 0.05, "next": 0.0, "seite": float(d.get("seite", 1.0)), "gehalten": false}
	return {"ok": true, "info": info()}


func info() -> Dictionary:
	return {"nacht": nacht, "wind": wind_an, "sturm": sturm, "boe": str(boe.get("phase", "")), "boeen": boeen, "gehalten": gehalten,
		"weggeweht": weggeweht, "maggie_drin": maggie_drin, "mauer": str(mauer.get("phase", "")), "mauer_offen": mauer_offen,
		"karte": _karte != null, "stunde": snappedf(float(main.hour()), 0.01), "abspann": _abspann != null and _abspann.visible,
		"startpunkt": startpunkt}


func aufraeumen() -> void:
	if nacht:
		nacht_setzen(false)
	if kit.ir_an:
		ir_setzen(false)
	if figur_sitzt and kit.figur != null and kit.figur.ok():
		_figur_sitzen(false)
	if _wind_pt != null and is_instance_valid(_wind_pt):
		_wind_pt.queue_free()
	_wind_pt = null
	if _layer != null and is_instance_valid(_layer):
		_layer.queue_free()
	for l in _schilder:
		if is_instance_valid(l):
			(l as Label3D).visible = true
	_schilder.clear()
	main.weather = "clear"
