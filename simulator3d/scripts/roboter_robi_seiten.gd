extends RefCounted
## Roboter-Labor «Robi» (Nr. robi-1): was im Labor nur für ihn gilt - Aufbau (bauen), Bedienfeld-Gruppen, Tasten und Controller
## (AKTIONEN), Blick des Kopfs von Hand, Texte. Muster: roboter_pro_seiten.gd (dieselben Namen, damit das Labor, die Steuerung,
## die SpaceMouse und die Höhle ihn an denselben Stellen ansprechen: lab.pro_seiten ist bei ihm diese Datei).
## Linker Stick laufen, rechter Stick Blick (Stick hoch = Blick hoch; «Y umkehren» gilt auch hier), LB / RB drehen.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const MODELL = preload("res://scripts/roboter_robi_labor.gd")
const ANTRIEB = preload("res://scripts/roboter_robi_antrieb.gd")
const ANZEIGE = preload("res://scripts/roboter_robi_anzeige.gd")
const SPEICHER := "user://robi_steuerung.json"
const TITEL := "Belegung von Robi: Tastatur und Controller"
const FUSS := "Der rechte Stick ist der Blick des Kopfs, «Y umkehren» aus den Einstellungen gilt auch hier."
const TASTEN_TEXT := "Pfeiltasten Blick · N gehen / rennen · J Hochsprung · L Weitsprung · O über das Hindernis · C Rolle vorwärts · T Salto · X winken · U umschauen · B aufstehen"
const KEYS := ["selbst_auf", "stoss_n", "springt_selbst", "tempo_geh", "tempo_renn"]                        # dazu gespeichert (roboter_labor.gd _save_store)
const BLICK_TEMPO := 90.0              # °/s bei vollem Stick
const BLICK_ZURUECK := 4.0             # s ohne Stick, dann schaut er beim Laufen wieder von selbst nach vorne
const BLICK_X := 90.0
const BLICK_Y := [-50.0, 40.0]
const STOSS := [5.0, 80.0]             # N·s
const STOESSE := [["vorne", "Von vorne"], ["hinten", "Von hinten"], ["links", "Von links"], ["rechts", "Von rechts"]]
const GELENKE := [["hz", "Hüfte drehen"], ["hx", "Hüfte spreizen"], ["hy", "Hüfte vor / zurück"], ["kn", "Knie"], ["fk", "Fuss kippen"], ["fn", "Fuss seitlich neigen"],
	["sk", "Schulter vor / zurück"], ["sx", "Arm abspreizen"], ["sz", "Oberarm drehen"], ["el", "Ellbogen"], ["hd", "Hand drehen"]]
const MITTE := [["ay", "Kopf schwenken"], ["ah", "Kopf nicken"], ["tz", "Taille drehen"], ["tk", "Taille beugen"]]

const AKTIONEN := [
	["vor", "Vorwärts", "halten"], ["zurueck", "Rückwärts", "halten"], ["links", "Seitwärts links", "halten"], ["rechts", "Seitwärts rechts", "halten"],
	["drehen_links", "Drehen links", "halten"], ["drehen_rechts", "Drehen rechts", "halten"],
	["blick_hoch", "Kamera: Blick hoch", "halten"], ["blick_runter", "Kamera: Blick runter", "halten"],
	["blick_links", "Kamera: Blick links", "halten"], ["blick_rechts", "Kamera: Blick rechts", "halten"], ["blick_mitte", "Kamera: Blick zur Mitte", "druck"],
	["schneller", "Schneller (halten)", "halten"], ["langsamer", "Langsamer (halten)", "halten"],
	["stopp", "Stopp", "druck"], ["neu", "Neu aufstellen", "druck"], ["winken", "Winken", "druck"], ["umschauen", "Umschauen", "druck"], ["aufstehen", "Aufstehen", "druck"],
	["gang_weiter", "Nächste Gangart", "druck"], ["hochsprung", "Hochsprung", "druck"], ["weitsprung", "Weitsprung", "druck"], ["hindernis", "Über das Hindernis", "druck"],
	["rolle", "Rolle vorwärts", "druck"], ["salto", "Salto", "druck"]]

var lab                                # roboter_labor.gd
var _still := 0.0                      # s since the right stick was last touched
var _w := {}


static func belegung() -> Dictionary:
	var a := func(i: int, d: int) -> Dictionary: return {"t": "achse", "i": i, "d": d}
	var b := func(i: int) -> Dictionary: return {"t": "knopf", "i": i}
	return {"tasten": {"vor": KEY_W, "zurueck": KEY_S, "links": KEY_A, "rechts": KEY_D, "drehen_links": KEY_Q, "drehen_rechts": KEY_E,
			"blick_hoch": KEY_UP, "blick_runter": KEY_DOWN, "blick_links": KEY_LEFT, "blick_rechts": KEY_RIGHT, "blick_mitte": KEY_HOME,
			"schneller": KEY_SHIFT, "langsamer": KEY_CTRL, "stopp": KEY_SPACE, "neu": KEY_R, "winken": KEY_X, "umschauen": KEY_U, "aufstehen": KEY_B,
			"gang_weiter": KEY_N, "hochsprung": KEY_J, "weitsprung": KEY_L, "hindernis": KEY_O, "rolle": KEY_C, "salto": KEY_T},
		"pad": {"vor": a.call(JOY_AXIS_LEFT_Y, -1), "zurueck": a.call(JOY_AXIS_LEFT_Y, 1), "links": a.call(JOY_AXIS_LEFT_X, -1), "rechts": a.call(JOY_AXIS_LEFT_X, 1),
			"drehen_links": b.call(JOY_BUTTON_LEFT_SHOULDER), "drehen_rechts": b.call(JOY_BUTTON_RIGHT_SHOULDER),
			"blick_hoch": a.call(JOY_AXIS_RIGHT_Y, -1), "blick_runter": a.call(JOY_AXIS_RIGHT_Y, 1),
			"blick_links": a.call(JOY_AXIS_RIGHT_X, -1), "blick_rechts": a.call(JOY_AXIS_RIGHT_X, 1), "blick_mitte": b.call(JOY_BUTTON_RIGHT_STICK),
			"schneller": a.call(JOY_AXIS_TRIGGER_RIGHT, 1), "langsamer": a.call(JOY_AXIS_TRIGGER_LEFT, 1), "stopp": b.call(JOY_BUTTON_A),
			"neu": b.call(JOY_BUTTON_Y), "winken": b.call(JOY_BUTTON_X), "umschauen": b.call(JOY_BUTTON_B), "aufstehen": b.call(JOY_BUTTON_START),
			"gang_weiter": b.call(JOY_BUTTON_DPAD_RIGHT), "hochsprung": b.call(JOY_BUTTON_DPAD_UP), "weitsprung": b.call(JOY_BUTTON_DPAD_LEFT), "hindernis": b.call(JOY_BUTTON_DPAD_DOWN),
			"rolle": b.call(JOY_BUTTON_BACK), "salto": b.call(JOY_BUTTON_LEFT_STICK)},
		"umkehren": [], "totzone": 0.15}


static func bauen(store: Dictionary, ziel: Node3D) -> Dictionary:
	"""wie roboter_labor.roboter_bauen(), für «robi»"""
	var vs: Dictionary = store.get("robi", {}) if store.get("robi", {}) is Dictionary else {}
	var model = MODELL.new()
	model.name = "laufroboter"
	var sp: Dictionary = vs.get("p", {}) if vs.get("p", {}) is Dictionary else {}
	for k in sp:
		model.set_param(k, sp[k])
	ziel.add_child(model)
	var bew = ANTRIEB.new()
	bew.m = model
	var sb: Dictionary = vs.get("bew", {}) if vs.get("bew", {}) is Dictionary else {}
	if sb.has("tempo_geh") or sb.has("tempo"):                 # (he always begins with walking; «tempo» alone: saved before he could run)
		bew.tempo = clampf(float(sb.get("tempo_geh", sb.get("tempo"))), ANTRIEB.TEMPO[0], ANTRIEB.TEMPO[1])
	if sb.has("tempo_renn"):
		bew._tempi["rennen"] = clampf(float(sb["tempo_renn"]), ANTRIEB.TEMPO_R[0], ANTRIEB.TEMPO_R[1])
	if sb.has("springt_selbst"):
		bew.springt_selbst = bool(sb["springt_selbst"])
	if sb.has("selbst_auf"):
		bew.selbst_auf = bool(sb["selbst_auf"])
	if sb.has("stoss_n"):
		bew.stoss_n = clampf(float(sb["stoss_n"]), STOSS[0], STOSS[1])
	var anz = ANZEIGE.new()
	anz.name = "anzeige"
	anz.m = model
	ziel.add_child(anz)
	var ki = load("res://scripts/roboter_fahrzeug_bewegung.gd").KiAus.new()      # (he keeps his balance himself: no Gang-KI)
	bew.ki = ki
	return {"model": model, "bew": bew, "anz": anz, "ki": ki, "ki_lernen": null, "pose": "stehen"}


# ---- jeden Physik-Schritt ------------------------------------------------------------------------------------------------------
func steuern(dt: float) -> void:
	"""right stick / arrow keys: the look of the head"""
	var s = lab.steu
	if s == null:
		return
	var v := Vector2(s.wert("blick_links") - s.wert("blick_rechts"), s.wert("blick_hoch") - s.wert("blick_runter"))
	if lab.main != null and lab.main.get("pad_inv_y") == true:
		var up: float = maxf(0.0, -s.achse(JOY_AXIS_RIGHT_Y)) - maxf(0.0, s.achse(JOY_AXIS_RIGHT_Y))
		v.y = clampf(v.y - 2.0 * up, -1.0, 1.0)              # (only the stick: the arrow keys keep their direction)
	blicken(lab.bew.arm, v, dt, lab.bew.laeuft())


func blicken(arm, v: Vector2, dt: float, laeuft: bool) -> void:
	if v.length() > 0.01:
		_still = 0.0
		arm.fest = false
		_blick(Vector2(arm.blick.x + v.x * BLICK_TEMPO * dt, arm.blick.y + v.y * BLICK_TEMPO * dt))
		return
	_still += dt
	if _still > BLICK_ZURUECK and laeuft and not arm.fest:
		arm.blick = arm.blick.move_toward(Vector2.ZERO, 60.0 * dt)


func _blick(v: Vector2) -> void:
	lab.bew.arm.blick = Vector2(clampf(v.x, -BLICK_X, BLICK_X), clampf(v.y, BLICK_Y[0], BLICK_Y[1]))
	for id in ["ay", "ah"]:                                    # (the sliders of the joints let go of the head)
		lab.bew.hand.erase(id)


func blick_setzen(v: Vector2) -> void:
	"""/control «arm» {"x", "y"}: he keeps looking there"""
	_blick(v)
	lab.bew.arm.fest = true
	auffrischen()


func aktion(akt: String) -> void:
	match akt:
		"blick_mitte":
			lab.bew.arm.fest = false
			_blick(Vector2.ZERO)
		"winken", "umschauen", "aufstehen", "hochsprung", "weitsprung", "hindernis", "rolle", "salto":
			lab.start_ablauf(akt)
			if lab.bew.mode == "ablauf" or not akt in ["rolle", "salto"]:      # (a trick that is not possible does not stop him)
				lab.manual = Vector3.ZERO
	auffrischen()


# ---- Bedienfeld ------------------------------------------------------------------------------------------------------------------
func seite_eigen() -> void:
	"""die Gruppen nur für ihn: «Gleichgewicht» (Reiter Fahren) und «Kopf und Kamera» (Reiter Haltung)"""
	var bew = lab.bew
	var pg: VBoxContainer = lab.gruppe("gleichgewicht", "Gleichgewicht", "fahren")
	var st := UI.small("", UI.TXT)
	pg.add_child(st)
	_w["zustand"] = st
	pg.add_child(UI.small(T.t("Er hält sich nur mit seinen Antrieben und den Füssen am Boden aufrecht. Ein Stoss bringt ihn aus dem Gleichgewicht: er fängt sich mit einem Schritt ab, bei zu viel fällt er.")))
	var gr := GridContainer.new()
	gr.columns = 2
	gr.add_theme_constant_override("h_separation", 6)
	gr.add_theme_constant_override("v_separation", 6)
	pg.add_child(gr)
	for e in STOESSE:
		var id: String = e[0]
		var b: Button = lab._button(gr, T.t(e[1]), func(): lab.bew.stossen(id), false, "stoss_" + id)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tooltip_text = T.t("Stösst ihn einmal gegen den Rumpf")
		_w["stoss_" + id] = b
	_w["stoss_n"] = lab._slider(pg, T.t("Stärke des Stosses"), STOSS[0], STOSS[1], 1.0, bew.stoss_n, "N·s", func(x: float):
		lab.bew.stoss_n = x
		lab.mark_dirty())
	var au: CheckButton = lab._toggle(pg, T.t("Steht selbst wieder auf"), bew.selbst_auf, func(on: bool):
		lab.bew.selbst_auf = on
		lab.mark_dirty())
	_w["selbst_auf"] = au
	var ab: Button = lab._button(pg, T.t("Aufstehen"), func(): aktion("aufstehen"), false, "aufstehen")
	_w["aufstehen"] = ab
	lab._button(pg, T.t("Neu aufstellen (R)"), lab.reset, false, "neu_aufstellen")
	var pk: VBoxContainer = lab.gruppe("kopf", "Kopf und Kamera", "haltung")
	pk.add_child(UI.small(T.t("Die Kamera sitzt im Kopf. Von Hand: rechter Stick oder Pfeiltasten. Beim Laufen schaut er nach einer Weile wieder nach vorne.")))
	_w["bx"] = lab._slider(pk, T.t("Blick links / rechts (+ links)"), -BLICK_X, BLICK_X, 1.0, bew.arm.blick.x, "°", func(x: float):
		_blick(Vector2(x, lab.bew.arm.blick.y))
		lab.bew.arm.fest = true)
	_w["by"] = lab._slider(pk, T.t("Blick hoch / runter (+ hoch)"), BLICK_Y[0], BLICK_Y[1], 1.0, bew.arm.blick.y, "°", func(x: float):
		_blick(Vector2(lab.bew.arm.blick.x, x))
		lab.bew.arm.fest = true)
	lab._button(pk, T.t("Blick zur Mitte"), func(): aktion("blick_mitte"), false, "stopp")
	auffrischen()


func seite_gang(pg: VBoxContainer) -> void:
	pg.add_child(UI.small(T.t("Er sucht jeden Tritt selbst. Vor einem Hindernis, das er nicht schafft, bleibt er stehen und sagt warum.")))
	pg.add_child(UI.small(T.t("Rennen: vorwärts, auch in Kurven. Seitwärts und rückwärts geht er. Vor einer Wand, einer Lücke oder unebenem Boden bremst er selbst.")))
	var sp: CheckButton = lab._toggle(pg, T.t("Springt selbst über Hindernisse"), lab.bew.springt_selbst, func(on: bool):
		lab.bew.springt_selbst = on
		lab.mark_dirty())
	sp.tooltip_text = T.t("Bleibt er vor einer Lücke oder einem Balken stehen, springt er von selbst hinüber, wenn er es schafft")
	_w["springt_selbst"] = sp


func seite_tempo(gt: VBoxContainer) -> void:
	_w["tempo"] = lab._slider(gt, T.t("Tempo"), lab.bew.tempo_bereich()[0], lab.bew.tempo_bereich()[1], 0.01, lab.bew.tempo, "m/s", func(x: float):
		lab.bew.tempo = x
		lab.mark_dirty())
	gt.add_child(UI.small(T.t("Vorwärts; rückwärts und seitwärts geht er langsamer.")))


func seite_gelenke(pg: Control) -> void:
	"""a slider for every drive; the legs belong to the balance, they only follow while he is held"""
	var hin := UI.small(T.t("Arme, Taille und Kopf gehen jederzeit von Hand. Die Beine braucht er fürs Gleichgewicht: sie folgen nur bei «Festhalten» (F)."))
	hin.set_meta("servo_ui", true)
	pg.add_child(hin)
	var top := VBoxContainer.new()
	top.set_meta("servo_ui", true)
	pg.add_child(top)
	for e in MITTE:
		lab._servo_slider(top, e[0], T.t(e[1]))
	for f in [["Arme", 6, 11, true], ["Beine", 0, 6, false]]:
		var box = UI.sub_fold(pg, T.t(f[0]), f[3])
		(box.get_meta("wrap") as Control).set_meta("servo_ui", true)
		for sd in ["l", "r"]:
			for g in GELENKE.slice(f[1], f[2]):
				lab._servo_slider(box, g[0] + sd, "%s · %s" % [T.t("Links") if sd == "l" else T.t("Rechts"), T.t(g[1])])


func auffrischen() -> void:
	if _w.is_empty() or lab == null or lab.bew == null:
		return
	var bew = lab.bew
	bew.gang_abgleichen()
	var regler := [_w.get("tempo", {})]                        # walking and running have their own range (also in the bar below)
	if lab.steu != null and lab.steu._ui.get("s_tempo") is Dictionary:
		regler.append(lab.steu._ui["s_tempo"])
	for d in regler:
		if not d.is_empty() and is_instance_valid(d["sl"]):
			var sl: HSlider = d["sl"]
			if not is_equal_approx(sl.max_value, bew.tempo_bereich()[1]):
				sl.set_block_signals(true)                     # (a new range must not change the speed)
				sl.min_value = 0.0
				sl.max_value = bew.tempo_bereich()[1]
				sl.min_value = bew.tempo_bereich()[0]
				sl.value = bew.tempo
				sl.set_block_signals(false)
				if d.has("val"):
					(d["val"] as Label).text = (d["fmt"] as Callable).call(bew.tempo).strip_edges()
	var l = _w.get("zustand")
	if l != null and is_instance_valid(l):
		var t := zusatz_text()
		(l as Label).text = T.t("Zustand: %s") % (t if t != "" else (T.t("Rennt") if bew.zustand == "rennt" else T.t("Geht") if bew.laeuft() else T.t("Im Gleichgewicht")))
		(l as Label).add_theme_color_override("font_color", UI.ORG if t != "" else UI.TXT)
	for e in [["bx", bew.arm.blick.x], ["by", bew.arm.blick.y], ["tempo", bew.tempo], ["stoss_n", bew.stoss_n]]:
		var d: Dictionary = _w.get(e[0], {})
		if not d.is_empty() and is_instance_valid(d["sl"]) and not is_equal_approx((d["sl"] as HSlider).value, e[1]):
			(d["sl"] as HSlider).set_value_no_signal(e[1])
			(d["val"] as Label).text = (d["fmt"] as Callable).call(e[1]).strip_edges()
	var c = _w.get("selbst_auf")
	if c != null and is_instance_valid(c):
		(c as CheckButton).set_pressed_no_signal(bew.selbst_auf)
	c = _w.get("springt_selbst")
	if c != null and is_instance_valid(c):
		(c as CheckButton).set_pressed_no_signal(bew.springt_selbst)
	var a = _w.get("aufstehen")
	if a != null and is_instance_valid(a):
		(a as Button).disabled = bew.zustand != "liegt"


# ---- Texte -----------------------------------------------------------------------------------------------------------------------
static func servo_name(id: String) -> String:
	for e in MITTE:
		if e[0] == id:
			return T.t(e[1])
	for e in GELENKE:
		if e[0] == id.left(2):
			return (T.t("Links") if id.ends_with("l") else T.t("Rechts")) + " · " + T.t(e[1])
	return id


func zusatz_text() -> String:
	"""für die Zeile «was macht er»"""
	return lab.bew.hinweis(T)


func dauer_text() -> String:
	return T.t("Beine: %d %% der grössten Kraft") % int(round(float(lab.model.spitzenlast()) * 100.0))


func set_arm(_a: String) -> void:                              # (/control «arm» des Vierbeiners Pro: er hat keinen Kamera-Arm)
	pass


func set_licht(_on: bool) -> void:
	pass
