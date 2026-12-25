extends Node
## Bergtal · «Das Hospiz» – drei Filmszenen (H2, Freigabe des Besitzers 24.12.2026). Ein Kind von bergtal_horror.gd («filme»);
## Geschichte, Rätsel und Karten bleiben. Die Kamera führt die vorhandene Regie der Kapitel (kit_regie.gd: Einstellungen,
## Zeitleiste, Sichtprüfung) auf einer kleinen Bühne (Buehne) statt auf dem Abenteuer-Kit.
##   * ankunft (vor der Karte der ersten Nacht): in der Dämmerung durch den Nebel zum Zelt, dann die Hütte im Grau, die Glocke.
##   * tuer (zweite Nacht, wenn die Hüttentür von selbst aufgeht): nah auf die Tür zu. Nicht, wenn man gerade zu Fuss ist, am
##     Wandkasten steht (hospiz_wege.gd) oder eine Karte offen ist: nie mitten im Spielen. Die Nacht läuft weiter.
##   * morgen (nach der dritten Nacht, vor der Schlusskarte): das Hospiz am Pass, der Nebel lichtet sich, dann ein Stück zurück: das Haus vor dem Berg.
## Überspringen jederzeit: Esc, Leertaste, Enter · Controller A, B oder Start · irgendwohin tippen oder der Knopf «Überspringen ×».
## Danach alles wie vorher: Ansicht, Tageszeit, Wetter, Nebel (_merken / _zurueck).
## Nie eine Sackgasse: geht die Szene gerade nicht, kommt sofort, was danach käme.
## Im Browser (Web-Ausgabe) ist hier alles aus: «Das Hospiz» bleibt dort, wie es ist (Besitzer 24.12.2026, 22:41) - an().
## Auch aus mit «Bewegung reduzieren». Lite: gleich, die Regie prüft dort nur halb so viele Punkte.

const T = preload("res://scripts/i18n.gd")
const Regie = preload("res://scripts/kit_regie.gd")
const Orte = preload("res://scripts/bergtal_orte.gd")

const GUARD := 0.4                     # s: der Klick, der die Szene ausgelöst hat, überspringt sie nicht
const SCHWARZ := 0.7                   # s: aus dem Schwarz / ins Schwarz

var h                                  # bergtal_horror.gd
var name_ := ""                        # die laufende Szene
var gezeigt: Array = []                # Tests
var _regie = null
var _b: Buehne = null
var _dann := Callable()
var _dauer := 0.0
var _phase := ""
var _vorher := {}
var _ebene: Control = null
var _sub: Label = null
var _schwarz: ColorRect = null
var _balken: Array = []


class Figur:
	## kit_regie.gd fragt nach der Figur: hier gibt es keine
	var zustand := "film"
	var akt := {}

	func ok() -> bool:
		return false


class Par:
	## Bühne in Welt-Koordinaten: s = x, q = z, h über dem Boden
	var main
	var schlucht = null

	func welt(s: float, q: float, hh := 0.0) -> Vector3:
		return Vector3(s, main.ground_y(s, q) + hh, q)


class Buehne:
	## was kit_regie.gd von seinem «kit» braucht
	var main
	var film
	var figur := Figur.new()
	var par := Par.new()
	var uhr := 0.0

	func tx(s: String) -> String:
		return s

	func stimme_rest() -> float:
		return 0.0

	func sag(text: String, _wer := "", _d := 0.0, _art := "") -> void:
		film._sub.text = text

	func film_eintrag(e: Dictionary, _sprung: bool) -> void:
		film._eintrag(e)


static func an() -> bool:
	"""im Browser-Simulator nie (dort bleibt «Das Hospiz», wie es ist); Meta «hospiz_wie_web»: Tests"""
	return not (OS.has_feature("web") or Engine.has_meta("hospiz_wie_web"))


func _ready() -> void:
	process_priority = 98                                   # nach der Kamera der Figur (95) und dem Wandkasten (97)


func laeuft() -> bool:
	return name_ != ""


func _zu_fuss() -> bool:
	var ex = h.main.get("explore")
	return ex != null and is_instance_valid(ex) and bool(ex.on)


func _haelt() -> bool:
	return laeuft()


# =======================================================================================================================
# zeigen, überspringen, aufräumen
# =======================================================================================================================
func zeigen(nm: String, dann := Callable()) -> bool:
	"""die Szene nm, danach dann() - geht sie nicht, sofort dann(). true = sie läuft"""
	ende()
	var geht: bool = an() and h.running and not h.paused and h.main.view_cam != null and h._hut != null and is_instance_valid(h._hut)
	if geht and h.main.has_method("motion_reduced") and h.main.motion_reduced():
		geht = false
	if geht and nm == "tuer" and (_zu_fuss() or h.wege.modus != "" or h.wege._kasten_sicht or (h._card != null and is_instance_valid(h._card))):
		geht = false
	if not geht:
		if dann.is_valid():
			dann.call()
		return false
	_b = Buehne.new()
	_b.main = h.main
	_b.film = self
	_b.par.main = h.main
	_regie = Regie.new(_b)
	_merken()
	h._clear_card()                                         # die Startkarte (von dort beginnt Nacht 1) bliebe sonst darüber
	name_ = nm
	_phase = str(h.phase)
	_dann = dann
	gezeigt.append(nm)
	_oberflaeche()
	var L: Array = call("_film_" + nm)
	_dauer = 0.0
	for e in L:
		_dauer = maxf(_dauer, float(e["t"]) + float(e.get("d", 0.0)))
	_regie.spiele(L, Callable())
	var ex = h.main.get("explore")
	if ex != null and ex.get("person") != null and not _haelt in ex.person.halte_haken:
		ex.person.halte_haken.append(_haelt)                # zu Fuss: die Figur steht solange
	return true


func ueberspringen() -> void:
	_fertig()


func _fertig() -> void:
	if not laeuft():
		return
	var cb := _dann
	ende()
	if cb.is_valid():
		cb.call()


func ende() -> void:
	"""weg damit, alles wie vorher (ohne das, was danach käme)"""
	if not laeuft():
		return
	name_ = ""
	_dann = Callable()
	_regie = null
	if _ebene != null and is_instance_valid(_ebene):
		_ebene.queue_free()
	_ebene = null
	_sub = null
	_schwarz = null
	_balken = []
	_zurueck()
	_b = null


func _merken() -> void:
	var m = h.main
	var c: Camera3D = m.view_cam
	var sp = h.spiel
	_vorher = {"xf": c.global_transform, "fov": c.fov, "near": c.near, "far": c.far, "modus": m.view_mode, "szene": str(m.scene),
			"stunde": m.hour(), "wetter": str(m.weather), "hud": h._hud.visible, "t0": Time.get_ticks_msec() / 1000.0,
			"blinki": sp._sag != null and sp._sag.visible}


func _zurueck() -> void:
	var m = h.main
	var v := _vorher
	_vorher = {}
	if v.is_empty():
		return
	if h.running and str(m.scene) == str(v["szene"]):
		if name_stellt_welt:
			m.set_hour(float(v["stunde"]))
			m.weather = str(v["wetter"])
		var c: Camera3D = m.view_cam
		c.fov = float(v["fov"])
		c.near = float(v["near"])
		c.far = float(v["far"])
		if not _zu_fuss():
			m.view_mode = int(v["modus"])
			c.global_transform = v["xf"]
	name_stellt_welt = false
	if str(h.phase) == "night" and bool(v["hud"]):
		h._hud.visible = true
	if bool(v["blinki"]) and h.running:                     # Blinkis Satz war solange verdeckt
		h.spiel._sag.visible = true
		h.spiel._sag_bis += Time.get_ticks_msec() / 1000.0 - float(v["t0"])


var name_stellt_welt := false          # die Szene hat Tageszeit und Wetter gestellt


# =======================================================================================================================
# die drei Szenen (Punkte in Welt-Koordinaten: x, z, Höhe über dem Boden)
# =======================================================================================================================
func _stunde_bei(von: float, bis: float, hoehe: float, steigend: bool) -> float:
	"""die erste Uhrzeit, zu der die Sonne so hoch (steigend) oder so tief steht: sieht zu jeder Jahreszeit gleich aus"""
	var x := von
	while x < bis:
		h.main.set_hour(x)
		var el: float = h.main.sun_pos().x
		if (el >= hoehe) if steigend else (el <= hoehe):
			break
		x += 0.1
	return minf(x, bis)


func _sicht(a: Vector3, b: Vector3) -> bool:
	"""nichts zwischen Kamera und Ziel (Boden, Wände)"""
	return _regie._blocker(a, b, 40) <= 0.0 and h.main.line_blocker(a, b).is_empty() and h.main.line_blocker(b, a).is_empty()


func _fahrt(t: float, d: float, wahl: Array, blick: Vector3, nur_frei := false) -> Dictionary:
	"""die erste Fahrt [von, nach] aus wahl (x, z, Höhe über dem Boden), die immer freie Sicht hat; keine: die erste (nur_frei: {})"""
	var best: Array = [] if nur_frei else wahl[0]
	for w in wahl:
		var ok := true
		for i in range(5):
			var u := i / 4.0
			var a: Vector3 = _b.par.welt(w[0].x, w[0].y, w[0].z).lerp(_b.par.welt(w[1].x, w[1].y, w[1].z), u)
			var lk := _b.par.welt(blick.x, blick.y, blick.z)
			ok = ok and a.y > h.main.ground_y(a.x, a.z) + 0.4 and _sicht(a, lk)
		if ok:
			best = w
			break
	if best.is_empty():
		return {}
	return {"t": t, "d": d, "k": "shot", "art": "fahrt", "s": best[0].x, "q": best[0].y, "h": best[0].z,
			"nach": [best[1].x, best[1].y, best[1].z], "blick": [blick.x, blick.y, blick.z], "fov": 55.0}


static func _xzh(p: Vector2, hh: float) -> Vector3:
	return Vector3(p.x, p.y, hh)


func _film_ankunft() -> Array:
	name_stellt_welt = true
	h.main.set_hour(_stunde_bei(14.0, 22.0, -1.0, false))
	var bp: Vector3 = h._bed_pos()
	var zelt := Vector2(bp.x, bp.z)
	var hp: Vector3 = h._hut.global_position
	var huette := Vector2(hp.x, hp.z)
	var u := (huette - zelt).normalized()
	var wahl := []
	for w in [0.0, 0.35, -0.35, 0.7, -0.7, 1.1, -1.1, 1.6, -1.6, 2.2, -2.2]:
		var v := u.rotated(w)
		var s := v.orthogonal()
		wahl.append([_xzh(zelt - v * 17.0 + s * 3.0, 2.4), _xzh(zelt - v * 8.0 + s * 2.2, 1.7)])
	var wahl2 := []
	var vorn3: Vector3 = h._hut.global_transform.basis.z
	var vorn := Vector2(vorn3.x, vorn3.z).normalized()
	for w in [0.25, -0.25, 0.5, -0.5, 0.0, 0.8, -0.8]:
		var v := vorn.rotated(w)
		wahl2.append([_xzh(huette + v * 21.0, 1.9), _xzh(huette + v * 15.0, 1.7)])
	return [_fahrt(0.0, 5.2, wahl, _xzh(zelt, 1.6)),
			{"t": 4.2, "k": "glocke", "d": 0.0},
			{"t": 4.4, "k": "sag", "text": T.t("(eine Kuhglocke – aber keine Kuh)")},
			_fahrt(5.2, 4.8, wahl2, _xzh(huette + vorn * 2.8, 1.7))]


func _film_tuer() -> Array:
	var xf: Transform3D = h._hut.global_transform
	var L := []
	for x in [1.9, -2.4, 0.6]:
		var a := xf * Vector3(x, 0, 9.5)
		var b := xf * Vector3(x * 0.35 - 0.3, 0, 5.4)
		L.append([Vector3(a.x, a.z, 1.7), Vector3(b.x, b.z, 1.5)])
	var z := xf * Vector3(-0.4, 0, 2.7)
	return [_fahrt(0.0, 4.8, L, Vector3(z.x, z.z, 1.2)), {"t": 0.3, "k": "sag", "text": T.t("(eine Tür knarrt – von selbst)")}]


func _tal(x: float, z: float, hh: float) -> Vector3:
	"""Tal-Koordinaten -> [Welt x, Welt z, Höhe]"""
	var w: Vector3 = h._bt.WG(x, z, 0.0)
	return Vector3(w.x, w.z, hh)


func _film_morgen() -> Array:
	name_stellt_welt = true
	h.main.set_hour(_stunde_bei(7.0, 11.0, 12.0, true))
	h.main.weather = "clear"
	var o: Array = Orte.B_HOSPICE                            # die Haustür schaut nach Osten (+x), dort geht die Sonne auf
	var hx := float(o[0])
	var hz := float(o[1])
	var wahl := []
	for w in [0.35, -0.35, 0.6, -0.6, 0.1]:
		var v := Vector2(1, 0).rotated(w)
		var p := Vector2(hx, hz)
		wahl.append([_tal(p.x + v.x * 38.0, p.y + v.y * 38.0, 2.0), _tal(p.x + v.x * 27.0, p.y + v.y * 27.0, 5.0)])
	var L := [{"t": 0.0, "k": "nebel", "von": 0.03, "nach": 0.0012, "d": 7.5}, _fahrt(0.0, 5.6, wahl, _tal(hx + 7.4, hz, 4.0))]
	# dann von der Passhöhe im Südosten: das Hospiz mit seiner Fensterfront vorne, dahinter Tal und Berge (nie der blosse Boden:
	# das Haus bleibt immer im Bild; nicht von oben, sonst sieht man nur das Dach)
	var sued := []
	for w in [0.95, 0.75, 1.15, 1.35, 0.55]:
		for hoch in [7.0, 9.0, 5.0]:
			for r in [44.0, 38.0, 52.0]:
				var v := Vector2(sin(w), cos(w))
				sued.append([_tal(hx + v.x * (r - 9.0), hz + v.y * (r - 9.0), hoch - 1.5), _tal(hx + v.x * r, hz + v.y * r, hoch + 1.5)])
	var e := _fahrt(5.6, 4.8, sued, _tal(hx + 7.4, hz + 1.0, 5.5), true)
	if not e.is_empty():
		L.append(e)
	return L                                                # (keiner frei: nur das Hospiz)


var _nebel := {}


func _eintrag(e: Dictionary) -> void:
	match str(e.get("k", "")):
		"glocke":
			var p: Vector3 = h._hut.global_position + Vector3(0, 1.0, 0)
			h._sound("bell", p, -8.0)
		"nebel":
			_nebel = e


# =======================================================================================================================
# jedes Bild
# =======================================================================================================================
func _process(dt: float) -> void:
	if not laeuft():
		return
	if not h.running or h.paused or str(h.phase) != _phase or h._hut == null or not is_instance_valid(h._hut):
		ende()                                              # Pause, nächste Phase: die Karte dazu kommt von dort
		return
	dt = minf(dt, 0.1)
	_b.uhr += dt
	var t: float = _regie.film_t + dt
	if t >= _dauer:
		_fertig()
		return
	_regie.tick(dt, dt, {})
	h._hud.visible = false
	if h.spiel._bar != null:
		h.spiel._bar.visible = false
	if h.spiel._sag != null:
		h.spiel._sag.visible = false
	if h._lamp != null and name_ != "tuer":                 # (die Stirnlampe hängt an der Ansicht: nur an der Tür leuchtet sie)
		h._lamp.visible = false
	if not _nebel.is_empty():
		var u := clampf(t / float(_nebel["d"]), 0.0, 1.0)
		h.main.env.fog_density = float(_nebel["von"]) * pow(float(_nebel["nach"]) / float(_nebel["von"]), u)
	_schwarz.color.a = maxf(1.0 - t / SCHWARZ, 1.0 - (_dauer - t) / SCHWARZ)
	var s: Vector2 = _ebene.get_viewport_rect().size
	for b in _balken:
		(b as ColorRect).size = Vector2(s.x, s.y * 0.1)
	(_balken[1] as ColorRect).position = Vector2(0, s.y * 0.9)


# =======================================================================================================================
# Bildschirm und Überspringen
# =======================================================================================================================
func _oberflaeche() -> void:
	h._ensure_ui()
	_nebel = {}
	_ebene = Control.new()
	_ebene.name = "hospiz_film"
	_ebene.set_anchors_preset(Control.PRESET_FULL_RECT)
	_ebene.mouse_filter = Control.MOUSE_FILTER_STOP
	_ebene.gui_input.connect(_getippt)
	h._ui.add_child(_ebene)
	_schwarz = ColorRect.new()
	_schwarz.color = Color.BLACK
	_schwarz.set_anchors_preset(Control.PRESET_FULL_RECT)
	_schwarz.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_ebene.add_child(_schwarz)
	for i in range(2):
		var c := ColorRect.new()
		c.color = Color.BLACK
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_ebene.add_child(c)
		_balken.append(c)
	_sub = Label.new()
	h._anchor(_sub, 0.5, 0.9, 0.5, 0.9, -340, -44, 340, -10)
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_sub.add_theme_font_size_override("font_size", 17)
	_sub.add_theme_color_override("font_color", Color(0.85, 0.87, 0.9))
	_sub.add_theme_color_override("font_outline_color", Color.BLACK)
	_sub.add_theme_constant_override("outline_size", 5)
	_ebene.add_child(_sub)
	var b := Button.new()
	b.name = "ueberspringen"
	b.text = T.t("Überspringen") + "  ×"
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", 15)
	h._anchor(b, 1.0, 0.0, 1.0, 0.0, -176, 12, -12, 56)
	b.pressed.connect(ueberspringen)
	_ebene.add_child(b)


func _bereit() -> bool:
	return laeuft() and _b.uhr > GUARD


func _getippt(ev: InputEvent) -> void:
	if ((ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT) or ev is InputEventScreenTouch) and ev.pressed and _bereit():
		_ebene.accept_event()
		ueberspringen()


func _input(ev: InputEvent) -> void:
	if not laeuft() or not (ev is InputEventKey and ev.pressed and not ev.echo):
		return
	if (ev as InputEventKey).keycode in [KEY_ESCAPE, KEY_SPACE, KEY_ENTER, KEY_KP_ENTER]:
		get_viewport().set_input_as_handled()
		if _bereit():
			ueberspringen()


func pad(devs: Array) -> bool:
	"""padmap.gd: true = die Szene läuft, der Controller gehört ihr"""
	if not laeuft():
		return false
	var pm = h.main.padmap
	if _bereit() and (pm.hit("a", devs) or pm.hit("b", devs) or pm.hit("start", devs)):
		ueberspringen()
	return true
