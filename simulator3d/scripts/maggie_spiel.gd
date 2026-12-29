extends Node
## «Maggie und der Bergkristall» spielt sich wie das erste Spiel «Die Karte des Grossvaters» (kit_*.gd; Besitzer 29.11.2026, 13:24).
## Ein Modul der Geschichte (maggie_story.gd MODULES: Kind des Story-Knotens, `main` und `story` gesetzt). Inhalt und Story
## bleiben, wie sie sind – dazu kommt nur das Spielgefühl des Kits:
##   * Figur ⇄ Maggie (wie kit_abenteuer.maggie_wechsel): Taste der Belegung «Person ⇄ Hund» von «Frei erkunden»
##     (erkunden_tasten.gd, user://erkunden_tasten.json – Standard H, Controller L3), Knopf «Maggie» unten rechts. Man steuert
##     Maggie mit W A S D / Stick wie die Figur (Shift / R2 = rennen), die Kamera folgt ihr, die Figur geht
##     seitlich versetzt hinterher, damit sie Maggie nicht verdeckt (an der
##     Leine der Geschichte: Maggie läuft nicht mehr als 25 m von der Figur weg). Gesperrt mit Hinweis: Filmszene / Karte /
##     Pause, zu zweit (dort steuert Spieler 2 Maggie: maggie_zwei.gd), Vorführung, Maggie ist beschäftigt (gräbt, schlüpft …).
##     Ihre Knöpfe (Riechen, Graben, Durchschlüpfen) gehen weiter. Beginnt ein Film / eine neue Etappe: wieder die Figur.
##   * Schlanker Bildschirm (wie kit_abenteuer._layers_aus): beim Start werden alle sichtbaren Ebenen (Fenster, Leisten,
##     Kamerabilder …) ausser denen der Geschichte unsichtbar gemacht und beim Ende genau so zurückgegeben. Das geschieht
##     EINMAL beim Start und beim Bau einer neuen Etappe nur für Ebenen, die es vorher noch gar nicht gab – was der Spieler
##     selbst öffnet (Pause → «Fenster zeigen», ein Fenster über eine Taste), bleibt offen. Kein dauerndes Wieder-Verstecken.
##   * Hilfe in Stufen, wenn man nicht weiterkommt (wie kit HINWEIS_STD / STECKEN_S): Fortschritt = eine Aufgabe erledigt,
##     ein Rastplatz erreicht, eine neue Etappe oder dem Ziel 8 m näher als je zuvor. Ohne Fortschritt sagt MoveEye nach 30 s
##     «Schau auf den Pfeil …», nach 55 s riecht Maggie die Spur zum Ziel (leuchtende Pfotenspuren), nach 90 s das Angebot
##     «Zum nächsten Ziel springen» im Pausenmenü. Kindermodus (main.kids_on): früher (20 / 35 / 60 s).
## Steuerbefehl: {"action": "maggie", "do": "spiel", "k": info | wechsel (on) | hilfe (stufe) | springen | fenster (on)}

const Pads = preload("res://scripts/pads.gd")   # die eine Controller-Liste, ohne SpaceMouse
const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const ETasten = preload("res://scripts/erkunden_tasten.gd")   # dieselbe Belegung wie «Frei erkunden» und das Kit

const LEINE := 25.0                   # m: so weit darf Maggie von der Figur weg (wie kit maggie_boden_frei, maggie_zwei LEINE)
const HILFE_S := [30.0, 55.0, 90.0]   # s ohne Fortschritt: Hinweis, Maggie riecht, «Zum nächsten Ziel springen»
const HILFE_KINDER := [20.0, 35.0, 60.0]
const SEITE := 1.8                    # m: die Figur geht so weit seitlich neben Maggie (vom Bild aus), damit sie sie nicht verdeckt
const NACH := 0.8                     # m: und so weit hinter ihr
const NAEHER := 8.0                   # m näher am Ziel als je zuvor = Fortschritt

var main
var story                             # maggie_story.gd
var gesteuert := false                # man steuert Maggie, die Figur folgt
var maggie_gesteuert: bool:           # derselbe Name wie im Kit (kit_abenteuer.maggie_gesteuert)
	get:
		return gesteuert
var test_mv := Vector2.ZERO           # Tests / Bilder: Stick (vor, rechts), solange ≠ 0
var hilfe_stufe := 0                  # 0 = keine, 1..3 = schon gegeben
var angebot := false                  # «Zum nächsten Ziel springen» im Pausenmenü
var fenster_an := false               # der Spieler hat die Fenster selbst zurückgeholt (Pause → «Fenster zeigen»)
var log_: Array = []
var _belegung = null
var _weg := {}                        # CanvasLayer -> true: von uns versteckt (zurück bei stop / «Fenster zeigen»)
var _gesehen := {}                    # instance id -> true: diese Ebene gab es schon (nie mehr von selbst verstecken)
var _t0 := 0.0                        # letzter Fortschritt (main.now())
var _merk := ""                       # Fortschritts-Fingerabdruck (Aufgaben, Rastplätze, Etappe)
var _best := INF                      # kleinster Abstand zum Ziel seit dem letzten Fortschritt
var _ziel_merk := Vector3.INF
var _sperre_t := -100.0
var _pad_vor := false
var _layer: CanvasLayer
var knopf: Button
var laeuft := false                    # Maggie wird gerade bewegt (steuern)


func _ready() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 61                                     # über der Geschichte (60), unter ihren Karten nichts verdeckt
	add_child(_layer)
	knopf = Button.new()
	knopf.name = "maggie_wechsel"
	knopf.focus_mode = Control.FOCUS_NONE
	knopf.theme = UI.theme()
	knopf.custom_minimum_size = Vector2(150, 44)
	knopf.anchor_left = 1.0
	knopf.anchor_right = 1.0
	knopf.anchor_top = 1.0
	knopf.anchor_bottom = 1.0
	knopf.offset_left = -170
	knopf.offset_right = -16
	knopf.offset_top = -96
	knopf.offset_bottom = -48
	knopf.pressed.connect(func(): wechsel(not gesteuert))
	knopf.visible = false
	_layer.add_child(knopf)
	if story != null:
		story.szene_bereit.connect(_on_szene)
		story.geschichte_beendet.connect(_on_ende)
	_ruhe_an.call_deferred()
	_fortschritt()


# ---- schlanker Bildschirm (wie kit_abenteuer._layers_aus / _layers_zurueck) ------------------------------------------------
func _eigen(n: Node) -> bool:
	"""eine Ebene der Geschichte selbst (Story-Knoten, seine Module: Maggies Knöpfe, zu zweit, Gefahr …)"""
	return story != null and (n == story or (story as Node).is_ancestor_of(n))


func _ruhe_an() -> void:
	"""beim Start: alles Sichtbare ausser der Geschichte weg; jede Ebene, die es jetzt gibt, ist «gesehen»"""
	if main == null or not is_inside_tree():
		return
	for n in get_tree().root.find_children("*", "CanvasLayer", true, false):
		var neu := not _gesehen.has(n.get_instance_id())
		_gesehen[n.get_instance_id()] = true
		if not neu or _eigen(n) or fenster_an or n.is_in_group("spiel_bleibt"):   # (Nr. sim-66: Bild und Hinweise der SpaceMouse)
			continue
		if (n as CanvasLayer).visible:
			_weg[n] = true
			(n as CanvasLayer).visible = false
	_log("ruhe:%d" % _weg.size())


func _ruhe_aus() -> void:
	for n in _weg:
		if is_instance_valid(n):
			(n as CanvasLayer).visible = true
	_weg = {}


func fenster(on: bool) -> void:
	"""Pause → «Fenster zeigen» / «Fenster ausblenden»: die Wahl des Spielers (zeigen = bleibt so, bis er es ändert)"""
	fenster_an = on
	story.GA.fenster(main, on)
	if on:
		_ruhe_aus()
		main.show_panel(true)
	else:
		main.show_panel(false)
		_gesehen = {}
		_ruhe_an()
	_log("fenster:" + ("an" if on else "aus"))


func versteckt() -> int:
	var n := 0
	for l in _weg:
		if is_instance_valid(l) and not (l as CanvasLayer).visible:
			n += 1
	return n


func _on_szene(_art: String) -> void:
	if gesteuert:
		wechsel(false, true)
	_ruhe_an()                                           # nur Ebenen, die es vorher nicht gab (z. B. von der neuen Szene)
	_fortschritt()


func _on_ende() -> void:
	gesteuert = false
	_ruhe_aus()


func _exit_tree() -> void:
	_ruhe_aus()


# ---- Figur ⇄ Maggie (wie kit_abenteuer.maggie_wechsel) ----------------------------------------------------------------------
func belegung():
	if _belegung == null:
		_belegung = ETasten.steu_neu()
	return _belegung


func wechsel_taste() -> int:
	return int((belegung().prof()["tasten"] as Dictionary).get("wechsel", 0))


func _pad_wechsel() -> bool:
	var b: Dictionary = (belegung().prof()["pad"] as Dictionary).get("wechsel", {})
	if b.is_empty():
		return false
	for j in Pads.geraete():
		if story != null and story.has_method("_zwei_eigen") and story._zwei_eigen(j):
			continue
		if str(b.get("t", "")) == "knopf":
			if Input.is_joy_button_pressed(j, int(b["i"])):
				return true
		elif Input.get_joy_axis(j, int(b["i"])) * float(b.get("d", 1)) > 0.6:
			return true
	return false


func hund():
	return story.get_node_or_null("maggie_hund") if story != null else null


func _zwei_aktiv() -> bool:
	var z = story.get_node_or_null("maggie_zwei") if story != null else null
	return z != null and bool(z.get("aktiv"))


func sperre() -> String:
	"""warum man jetzt nicht zu Maggie wechseln kann ("" = es geht) – dieselben Gründe / Texte wie im Kit"""
	var h = hund()
	if h == null or h.hund == null or not is_instance_valid(h.hund):
		return "Maggie ist nicht dabei"
	if story == null or not bool(story.running):
		return "Gerade nicht"
	if str(story.phase) in ["film", "finale_cut", "abspann", "reise"]:
		return "Filmszene"
	if not str(story.phase) in story.WALK:
		return "Gerade nicht"
	if bool(story.demo) or _zwei_aktiv():
		return "Gerade nicht"
	var a = story.spieler()
	if a == null or bool(a.frozen):
		return "Gerade nicht"
	if not gesteuert and str(h.zustand_hund) != "folgen":
		return "Maggie ist gerade beschäftigt"
	return ""


func wechsel(on: bool, still := false) -> bool:
	if on == gesteuert:
		return true
	var h = hund()
	if on:
		var gr := sperre()
		if gr != "":
			if main.now() - _sperre_t > 0.8:
				_sperre_t = main.now()
				story.tipp(T.t("Maggie steuern geht gerade nicht") + " · " + T.t(gr))
			_log("gesperrt:" + gr)
			return false
		gesteuert = true
		h.set("gesteuert", true)
		var k := OS.get_keycode_string(wechsel_taste()) if wechsel_taste() != 0 else ""
		story.tipp(T.t("Du steuerst jetzt Maggie") + (" · %s = %s" % [k, T.t("zurück zur Figur")] if k != "" else ""))
		_log("maggie:an")
		return true
	gesteuert = false
	if h != null:
		h.set("gesteuert", false)
	if not still and story != null:
		story.tipp(T.t("Du steuerst wieder die Figur"))
	_log("maggie:aus")
	return true


func maggie_wechsel(on: bool, still := false) -> bool:
	"""derselbe Name wie im Kit (kit_abenteuer.maggie_wechsel)"""
	return wechsel(on, still)


func kamera_pos():
	"""maggie_story._follow_xform: während man Maggie steuert, folgt die Kamera ihr (null = der Figur)"""
	var h = hund()
	if gesteuert and h != null and h.hund != null and is_instance_valid(h.hund):
		return (h.hund as Node3D).global_position
	return null


func kamera_richtung():
	var h = hund()
	if gesteuert and h != null and h.hund != null and is_instance_valid(h.hund):
		return float(h.hund.get("heading"))
	return null


func steuern(a, mv: Vector2, run: bool, dt: float) -> void:
	"""maggie_story._steer, solange gesteuert: mv (Welt x, z) bewegt Maggie, die Figur geht seitlich versetzt neben / hinter ihr"""
	var h = hund()
	var b = story._bt()
	if h == null or h.hund == null or not is_instance_valid(h.hund) or b == null:
		wechsel(false, true)
		return
	var hw: Vector3 = (h.hund as Node3D).global_position
	var fp: Vector3 = a.global_position
	laeuft = mv.length() >= 0.1
	if str(h.zustand_hund) == "folgen":
		if mv.length() < 0.1:
			h.stop(h.hund, dt)
		else:
			var nw := hw + Vector3(mv.x, 0, mv.y).normalized() * 1.5
			if Vector2(nw.x - fp.x, nw.z - fp.z).length() > LEINE and Vector2(nw.x - fp.x, nw.z - fp.z).length() > Vector2(hw.x - fp.x, hw.z - fp.z).length():
				h.stop(h.hund, dt)                           # an der Leine: nicht weiter weg von der Figur
			else:
				var tq: Vector3 = b.V(nw)
				h.idle(h.hund, "")
				h.walk(h.hund, Vector3(tq.x, 0, tq.z), (4.5 if run else 2.0) * clampf(mv.length(), 0.0, 1.0), dt)
	# the figure walks beside Maggie, offset sideways to the view (not between camera and Maggie, Besitzer 29.11.2026):
	# a point SEITE m to the side and NACH m behind her, seen from the camera; it keeps the side it is already on
	var cy: float = float(story.cam_yaw)
	var fwd := Vector2(-sin(cy), -cos(cy))
	var rt := Vector2(cos(cy), -sin(cy))
	var rel := Vector2(fp.x - hw.x, fp.z - hw.z)
	var seite := -1.0 if rel.dot(rt) < 0.0 else 1.0
	var ziel := Vector2(hw.x, hw.z) - fwd * NACH + rt * SEITE * seite
	var dz := ziel - Vector2(fp.x, fp.z)
	a.ctl_run = run or rel.length() > 3.5                   # (Maggie trabt: die Figur rennt, sonst bleibt sie zurück)
	if dz.length() > 0.5:
		a.ctl_move = dz.normalized() * clampf((dz.length() - 0.3) / 1.0, 0.35, 1.0)
	else:
		a.ctl_move = Vector2.ZERO


# ---- Eingabe -----------------------------------------------------------------------------------------------------------
func _unhandled_input(ev: InputEvent) -> void:
	if story == null or not bool(story.running) or bool(story.demo):
		return
	if ev is InputEventKey and ev.pressed and not ev.echo and not main.typing():
		var k := wechsel_taste()
		if k != 0 and ((ev as InputEventKey).keycode == k or (ev as InputEventKey).physical_keycode == k):
			if str(story.phase) in story.WALK:
				wechsel(not gesteuert)
				get_viewport().set_input_as_handled()


func _process(dt: float) -> void:
	if story == null or not bool(story.running):
		knopf.visible = false
		return
	var p := _pad_wechsel()
	if p and not _pad_vor and str(story.phase) in story.WALK:
		wechsel(not gesteuert)
	_pad_vor = p
	if gesteuert:
		var gr := sperre()
		if gr != "" and gr != "Maggie ist gerade beschäftigt":
			wechsel(false, true)
			if gr != "Filmszene":
				story.tipp(T.t("Zurück zur Figur") + " · " + T.t(gr))
	var h = hund()
	knopf.visible = str(story.phase) in story.WALK and h != null and h.hund != null and not bool(story.demo) and not _zwei_aktiv() \
			and bool(story._hud.visible) and (not story._gamen() or story.GA.finger(main))   # Nr. sim-62: beim Gamen am PC die Taste
	var y := -96.0
	if story._gamen() and story._bild_b() < 1100.0:        # (Handy: über Maggies Knöpfen)
		y = -210.0 if story._schmal() else (-112.0 if story._quer() else -160.0)
	knopf.offset_top = y
	knopf.offset_bottom = y + 44.0 if y < -100.0 else -48.0
	if knopf.visible:
		var tx := T.t("Zurück zur Figur") if gesteuert else T.t("Maggie")
		var k := OS.get_keycode_string(wechsel_taste()) if wechsel_taste() != 0 else ""
		if k != "":
			tx += " (" + k + ")"
		if knopf.text != tx:
			knopf.text = tx
	_hilfe_tick(dt)


# ---- Hilfe in Stufen ---------------------------------------------------------------------------------------------------
func _zeiten() -> Array:
	return HILFE_KINDER if main.get("kids_on") == true else HILFE_S


func _fingerabdruck() -> String:
	var n := 0
	for id in story._tasks:
		n += 1 if bool(story._tasks[id]["done"]) else 0
	var r := 0
	for e in story._rests:
		r += 1 if bool(e["reached"]) else 0
	return "%s|%s|%d|%d" % [story.region, story.phase if str(story.phase) in story.WALK else "", n, r]


func _fortschritt() -> void:
	_t0 = main.now() if main != null else 0.0
	hilfe_stufe = 0
	angebot = false
	_best = INF


func _hilfe_tick(dt: float) -> void:
	if not str(story.phase) in story.WALK or bool(story.demo):
		if str(story.phase) == "pause":
			_t0 += dt                                     # Pause: die Uhr steht (die Stufe bleibt)
		else:
			_fortschritt()                                # Film, Karte, Reise: neu zählen
		return
	var fa := _fingerabdruck()
	if fa != _merk:
		_merk = fa
		_fortschritt()
		return
	var g: Array = story._next_goal()
	if not g.is_empty():
		var gp: Vector3 = g[0]
		if gp.distance_to(_ziel_merk) > 3.0:
			_ziel_merk = gp                               # ein neues Ziel: neu messen
			_fortschritt()
		var d := Vector2(gp.x - story.spieler_pos().x, gp.z - story.spieler_pos().z).length()
		if _best == INF:
			_best = d
		elif d < _best - NAEHER:
			_best = d
			_fortschritt()
			return
	var z := _zeiten()
	var t: float = main.now() - _t0
	if hilfe_stufe < 3 and t > float(z[hilfe_stufe]):
		hilfe_jetzt(hilfe_stufe + 1)


func hilfe_jetzt(stufe: int) -> void:
	"""Stufe 1: MoveEye zeigt auf den Pfeil · 2: Maggie riecht die Spur zum Ziel · 3: «Zum nächsten Ziel springen» (Pause)"""
	hilfe_stufe = maxi(hilfe_stufe, stufe)
	match stufe:
		1:
			story.moveeye_sagt(T.t("Schau auf den Pfeil oben: er zeigt dir, wohin es weitergeht."))
		2:
			var h = hund()
			var g: Array = story._next_goal()
			var b = story._bt()
			if h != null and h.hund != null and is_instance_valid(h.hund) and not g.is_empty() and b != null:
				var zt: Vector3 = b.V(g[0])
				h._pfoten_legen(h.ppos(h.hund), zt, 14.0)
				story.tipp(T.t("Maggie riecht etwas! Folge den leuchtenden Pfotenspuren."))
			else:
				story.moveeye_sagt(T.t("Schau auf den Pfeil oben: er zeigt dir, wohin es weitergeht."))
		3:
			angebot = true
			story.moveeye_sagt(T.t("Hängst du fest? Im Pausenmenü (Esc) kannst du zum nächsten Ziel springen."))
	_log("hilfe:%d" % stufe)


func springen() -> bool:
	"""Pausenmenü «Zum nächsten Ziel springen»: die Figur steht kurz vor dem nächsten Ziel, Maggie daneben"""
	var g: Array = story._next_goal()
	if g.is_empty():
		return false
	if gesteuert:
		wechsel(false, true)
	var gp: Vector3 = g[0]
	var a = story.spieler()
	var von: Vector3 = a.global_position if a != null else gp
	var rk := Vector3(von.x - gp.x, 0, von.z - gp.z)
	rk = rk.normalized() * 3.0 if rk.length() > 0.5 else Vector3(0, 0, 3.0)
	story._place_player(gp + rk)
	var h = hund()
	if h != null and h.hund != null and is_instance_valid(h.hund):
		var b = story._bt()
		if b != null:
			h.place(h.hund, b.V(gp + rk + Vector3(1.2, 0, 1.0)))
	story._cam_snap()
	_fortschritt()
	_log("springen")
	return true


func pause_extras() -> Array:
	"""maggie_story._pause: «Zum nächsten Ziel springen» (nach Stufe 3), zuoberst und blau"""
	if not angebot:
		return []
	return [[T.t("Zum nächsten Ziel springen"), "flag", func():
		story._unpause()
		springen(), true, "springen"]]


func pause_anzeigen() -> Array:
	"""Pause › Optionen › Anzeigen: «Fenster zeigen» (ein = alle Fenster des Simulators sind da)"""
	return [story.GA.schalter("fenster_zeigen", T.t("Fenster zeigen"), fenster_an, func(v: bool):
		fenster(v)
		story._unpause())]


func hilfe_text() -> String:
	var k := OS.get_keycode_string(wechsel_taste()) if wechsel_taste() != 0 else ""
	return (" · " + T.t("%s Maggie", [k])) if k != "" else ""


func _log(s: String) -> void:
	log_.append(s)
	if log_.size() > 40:
		log_.pop_front()


func info() -> Dictionary:
	return {"gesteuert": gesteuert, "sperre": sperre(), "hilfe_stufe": hilfe_stufe, "angebot": angebot, "fenster_an": fenster_an,
			"versteckt": versteckt(), "ohne_fortschritt": snappedf(main.now() - _t0, 0.1), "kinder": main.get("kids_on") == true,
			"taste": OS.get_keycode_string(wechsel_taste()) if wechsel_taste() != 0 else "", "log": log_.slice(-10)}


func control(d: Dictionary) -> Dictionary:
	match str(d.get("k", "info")):
		"wechsel":
			var ok := wechsel(bool(d.get("on", not gesteuert)))
			return {"ok": ok, "spiel": info()}
		"hilfe":
			hilfe_jetzt(int(d.get("stufe", hilfe_stufe + 1)))
		"springen":
			return {"ok": springen(), "spiel": info()}
		"fenster":
			fenster(bool(d.get("on", not fenster_an)))
	return {"ok": true, "spiel": info()}
