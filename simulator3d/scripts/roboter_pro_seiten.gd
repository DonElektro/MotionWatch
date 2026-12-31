extends RefCounted
## Roboter-Labor «Vierbeiner Pro»: was im Labor nur für ihn gilt - Aufbau (bauen), Bedienfeld-Gruppen, Tasten und Controller
## (AKTIONEN), Kamera-Arm von Hand (rechter Stick), Texte. roboter_labor.gd, roboter_steuerung.gd und die Höhle rufen nur hier an.
## Rechter Stick = Blick der Kamera (Stick hoch = Blick hoch; «Y umkehren» gilt auch hier), linker Stick laufen, LB / RB drehen.

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const MODELL = preload("res://scripts/roboter_pro_modell.gd")
const BEWEGUNG = preload("res://scripts/roboter_pro_bewegung.gd")
const ANZEIGE = preload("res://scripts/roboter_anzeige.gd")
const KEYS := ["hoehe", "spreiz", "tempo", "schritt_laenge", "schritt_hoehe", "anpassen", "knie_auto"]
const BEREICH := {"hoehe": [0.20, 0.46], "spreiz": [-0.05, 0.20], "tempo": [0.05, 0.80], "schritt_laenge": [0.06, 0.28], "schritt_hoehe": [0.02, 0.14]}
const SPEICHER := "user://pro_steuerung.json"
const ARM := [["normal", "Normal"], ["hoch", "Hoch hinaus"], ["tief", "Unter den Körper"], ["mulde", "In die Mulde"]]
# Kletter-Strecken (nur in der Welt dieses Modells): [id, Name, Höhe je Stufe, Stufen, z]
const KLETTER_X := -2.6
const STRECKEN := [["block_20", "Block 20 cm", 0.20, 1, 3.0], ["block_24", "Block 24 cm", 0.24, 1, -6.0], ["block_28", "Block 28 cm", 0.28, 1, -3.0], ["treppe_hoch", "Treppe 3 × 16 cm", 0.16, 3, 6.0]]
const AUFTRITT := 0.42
const BLICK_TEMPO := 90.0              # °/s bei vollem Stick
const BLICK_ZURUECK := 4.0             # s ohne Stick, dann schaut er beim Laufen wieder von selbst nach vorne

const AKTIONEN := [
	["vor", "Vorwärts", "halten"], ["zurueck", "Rückwärts", "halten"], ["links", "Seitwärts links", "halten"], ["rechts", "Seitwärts rechts", "halten"],
	["drehen_links", "Drehen links", "halten"], ["drehen_rechts", "Drehen rechts", "halten"],
	["blick_hoch", "Kamera: Blick hoch", "halten"], ["blick_runter", "Kamera: Blick runter", "halten"],
	["blick_links", "Kamera: Blick links", "halten"], ["blick_rechts", "Kamera: Blick rechts", "halten"], ["blick_mitte", "Kamera: Blick zur Mitte", "druck"],
	["arm_weiter", "Kamera-Arm: normal, hoch, unter den Körper", "druck"], ["licht", "Licht an der Kamera", "druck"],
	["hoeher", "Körper höher", "halten"], ["tiefer", "Körper tiefer", "halten"],
	["schneller", "Schneller (halten)", "halten"], ["langsamer", "Langsamer (halten)", "halten"],
	["stopp", "Stopp", "druck"], ["neu", "Neu aufstellen", "druck"], ["gang_weiter", "Nächste Gangart", "druck"], ["gang_zurueck", "Vorherige Gangart", "druck"],
	["umdrehen", "Umdrehen (Oberseite, Rücken)", "druck"], ["knie_vorne", "Knie vorne umschalten", "druck"], ["knie_hinten", "Knie hinten umschalten", "druck"],
	["koerper", "Körper verschieben ein / aus", "druck"]]

var lab                                # roboter_labor.gd
var _still := 0.0                      # s since the right stick was last touched
var _w := {}


static func belegung() -> Dictionary:
	var a := func(i: int, d: int) -> Dictionary: return {"t": "achse", "i": i, "d": d}
	var b := func(i: int) -> Dictionary: return {"t": "knopf", "i": i}
	return {"tasten": {"vor": KEY_W, "zurueck": KEY_S, "links": KEY_A, "rechts": KEY_D, "drehen_links": KEY_Q, "drehen_rechts": KEY_E,
			"blick_hoch": KEY_UP, "blick_runter": KEY_DOWN, "blick_links": KEY_LEFT, "blick_rechts": KEY_RIGHT, "blick_mitte": KEY_HOME,
			"arm_weiter": KEY_C, "licht": KEY_L, "hoeher": KEY_PAGEUP, "tiefer": KEY_PAGEDOWN, "schneller": KEY_SHIFT, "langsamer": KEY_CTRL,
			"stopp": KEY_SPACE, "neu": KEY_R, "gang_weiter": KEY_N, "umdrehen": KEY_U, "knie_vorne": KEY_J, "knie_hinten": KEY_B, "koerper": KEY_V},
		"pad": {"vor": a.call(JOY_AXIS_LEFT_Y, -1), "zurueck": a.call(JOY_AXIS_LEFT_Y, 1), "links": a.call(JOY_AXIS_LEFT_X, -1), "rechts": a.call(JOY_AXIS_LEFT_X, 1),
			"drehen_links": b.call(JOY_BUTTON_LEFT_SHOULDER), "drehen_rechts": b.call(JOY_BUTTON_RIGHT_SHOULDER),
			"blick_hoch": a.call(JOY_AXIS_RIGHT_Y, -1), "blick_runter": a.call(JOY_AXIS_RIGHT_Y, 1),
			"blick_links": a.call(JOY_AXIS_RIGHT_X, -1), "blick_rechts": a.call(JOY_AXIS_RIGHT_X, 1), "blick_mitte": b.call(JOY_BUTTON_RIGHT_STICK),
			"arm_weiter": b.call(JOY_BUTTON_X), "licht": b.call(JOY_BUTTON_B), "hoeher": b.call(JOY_BUTTON_DPAD_UP), "tiefer": b.call(JOY_BUTTON_DPAD_DOWN),
			"schneller": a.call(JOY_AXIS_TRIGGER_RIGHT, 1), "langsamer": a.call(JOY_AXIS_TRIGGER_LEFT, 1), "stopp": b.call(JOY_BUTTON_A),
			"neu": b.call(JOY_BUTTON_Y), "gang_weiter": b.call(JOY_BUTTON_DPAD_RIGHT), "gang_zurueck": b.call(JOY_BUTTON_DPAD_LEFT),
			"umdrehen": b.call(JOY_BUTTON_START), "koerper": b.call(JOY_BUTTON_BACK)},
		"umkehren": [], "totzone": 0.15}


static func bauen(store: Dictionary, ziel: Node3D) -> Dictionary:
	"""wie roboter_labor.roboter_bauen(), für «kp»"""
	var vs: Dictionary = store.get("kp", {}) if store.get("kp", {}) is Dictionary else {}
	var model = MODELL.new()
	model.name = "laufroboter"
	var sp: Dictionary = vs.get("p", {}) if vs.get("p", {}) is Dictionary else {}
	for k in sp:
		model.set_param(k, sp[k])
	ziel.add_child(model)
	var bew = BEWEGUNG.new()
	bew.m = model
	bew.arm.m = model
	bew.gang = "auto"
	var sb: Dictionary = vs.get("bew", {}) if vs.get("bew", {}) is Dictionary else {}
	for k in KEYS:
		if sb.has(k):
			bew.set(k, bool(sb[k]) if k in ["anpassen", "knie_auto"] else clampf(float(sb[k]), BEREICH[k][0], BEREICH[k][1]))
	var anz = ANZEIGE.new()
	anz.name = "anzeige"
	anz.m = model
	ziel.add_child(anz)
	var ki = load("res://scripts/roboter_fahrzeug_bewegung.gd").KiAus.new()      # (its gaits are its own: no Gang-KI)
	bew.ki = ki
	return {"model": model, "bew": bew, "anz": anz, "ki": ki, "ki_lernen": null, "pose": str(vs.get("pose", "stehen"))}


static func gelaende(world: Node3D, G) -> Dictionary:
	"""the climbing lanes (roboter_gelaende.gd makes the boxes); -> starts"""
	var out := {}
	for e in STRECKEN:
		var z: float = e[4]
		for k in range(int(e[3])):
			G._box(world, Vector3(KLETTER_X + k * AUFTRITT, 0.0, z - 0.8), Vector3(KLETTER_X + (int(e[3]) - 1) * AUFTRITT + 1.3, (k + 1) * float(e[2]), z + 0.8), G._plain(Color("#8f8a80")), 1.0, str(e[0]))
		G._sign(world, Vector3(KLETTER_X - 0.2, 0.75, z - 0.9), T.t(e[1]))
		out[e[0]] = Transform3D(Basis(), Vector3(KLETTER_X - 0.95, 0.0, z))
	return out


static func ende(id: String) -> float:
	"""x of the rear legs when the lane is done (INF = not one of these)"""
	for e in STRECKEN:
		if e[0] == id:
			return KLETTER_X + (int(e[3]) - 1) * AUFTRITT + 0.12
	return INF


# ---- jeden Physik-Schritt ------------------------------------------------------------------------------------------------------
func steuern(dt: float) -> void:
	"""right stick / arrow keys: the look of the camera; let go for a while and walk = it looks ahead by itself again"""
	var s = lab.steu
	var arm = lab.bew.arm
	if s == null:
		return
	var v := Vector2(s.wert("blick_links") - s.wert("blick_rechts"), s.wert("blick_hoch") - s.wert("blick_runter"))
	if lab.main != null and lab.main.get("pad_inv_y") == true:
		var up: float = maxf(0.0, -s.achse(JOY_AXIS_RIGHT_Y)) - maxf(0.0, s.achse(JOY_AXIS_RIGHT_Y))
		v.y -= 2.0 * up if absf(up) > 0.0 else 0.0          # (only the stick: the arrow keys keep their direction)
		v.y = clampf(v.y, -1.0, 1.0)
	blicken(arm, v, dt, lab.bew.mode == "gang" and lab.bew.cmd != Vector3.ZERO)


func blicken(arm, v: Vector2, dt: float, laeuft: bool) -> void:
	if v.length() > 0.01:
		_still = 0.0
		if arm.art == "hand":
			arm.art = "auto"
		arm.fest = false
		arm.blick.x = clampf(arm.blick.x + v.x * BLICK_TEMPO * dt, -170.0, 170.0)
		arm.blick.y = clampf(arm.blick.y + v.y * BLICK_TEMPO * dt, -80.0, 80.0)
		return
	_still += dt
	if _still > BLICK_ZURUECK and laeuft and not arm.fest:
		arm.blick = arm.blick.move_toward(Vector2.ZERO, 60.0 * dt)


func aktion(akt: String) -> void:
	var bew = lab.bew
	match akt:
		"blick_mitte":
			bew.arm.blick = Vector2.ZERO
			bew.arm.fest = false
		"arm_weiter":
			var ids := ["normal", "hoch", "tief"]
			set_arm(ids[(ids.find(bew.arm.hebel) + 1) % 3] if bew.arm.art == "auto" else "normal")
		"licht":
			set_licht(not lab.model.licht_an)
		"umdrehen":
			lab.start_ablauf("drehen")
		"knie_vorne", "knie_hinten":
			lab.start_ablauf(akt)
	auffrischen()


func set_arm(a: String) -> void:
	lab.bew.arm.waehle(a)
	auffrischen()


func set_licht(on: bool) -> void:
	lab.model.set_licht(on)
	auffrischen()


# ---- Bedienfeld ------------------------------------------------------------------------------------------------------------------
func seite_arm(pg: VBoxContainer) -> void:
	"""die Gruppe «Kamera-Arm» (Reiter Haltung)"""
	pg.add_child(UI.small(T.t("Der Arm schaut von selbst in Laufrichtung und hält das Bild ruhig. Von Hand: rechter Stick oder Pfeiltasten. Droht ein Sturz, klappt er in die Mulde.")))
	var gr := GridContainer.new()
	gr.columns = 2
	gr.add_theme_constant_override("h_separation", 6)
	gr.add_theme_constant_override("v_separation", 6)
	pg.add_child(gr)
	for a in ARM:
		var id: String = a[0]
		var b: Button = lab._button(gr, T.t(a[1]), func(): set_arm(id), false, "arm_" + id)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_w["arm_" + id] = b
	var arm = lab.bew.arm
	_w["bx"] = lab._slider(pg, T.t("Blick links / rechts (+ links)"), -170.0, 170.0, 1.0, arm.blick.x, "°", func(x: float):
		arm.blick.x = x
		_von_hand(arm))
	_w["by"] = lab._slider(pg, T.t("Blick hoch / runter (+ hoch)"), -80.0, 80.0, 1.0, arm.blick.y, "°", func(x: float):
		arm.blick.y = x
		_von_hand(arm))
	lab._button(pg, T.t("Blick zur Mitte"), func(): aktion("blick_mitte"), false, "stopp")
	_w["licht"] = lab._toggle(pg, T.t("Licht an der Kamera (L)"), lab.model.licht_an, func(on: bool): lab.model.set_licht(on))
	auffrischen()


func _von_hand(arm) -> void:
	arm.fest = true                                        # (set with the slider: it stays there)
	if arm.art == "hand":
		arm.art = "auto"


func seite_gang(pg: VBoxContainer) -> void:
	_w["knie_auto"] = lab._toggle(pg, T.t("Knie automatisch (nach dem Hindernis)"), lab.bew.knie_auto, func(on: bool):
		lab.bew.knie_auto = on
		lab.mark_dirty())
	pg.add_child(UI.small(T.t("Klettern: Stufen und Blöcke sicher bis %d cm, bis %d cm gelingt es nicht immer. «Automatisch» klettert von selbst.") % [int(BEWEGUNG.KLETTERN.STUFE_SICHER * 100.0), int(BEWEGUNG.KLETTERN.STUFE_MAX * 100.0)]))


func seite_tempo(gt: VBoxContainer) -> void:
	var bew = lab.bew
	for e in [["tempo", "Tempo", "m/s", 0.05], ["hoehe", "Körperhöhe über dem Boden", "m", 0.01], ["spreiz", "Füsse seitlich", "m", 0.01],
			["schritt_laenge", "Schrittlänge", "m", 0.01], ["schritt_hoehe", "Schritthöhe", "m", 0.01]]:
		var k: String = e[0]
		_w[k] = lab._slider(gt, T.t(e[1]), BEREICH[k][0], BEREICH[k][1], e[3], float(bew.get(k)), e[2], func(x: float):
			bew.set(k, x)
			if bew.mode == "" and lab.last_pose == "stehen" and k in ["hoehe", "spreiz"]:
				lab.apply_pose("stehen")
			lab.mark_dirty())


func seite_gelenke(pg: VBoxContainer, i: int, sd: String, seite: String) -> void:
	"""der Fuss eines Beins (die Hüfte und das Knie macht das Labor)"""
	for e in [["fk", "Fuss kippen"], ["fn", "Fuss seitlich neigen"], ["fd", "Fuss drehen"]]:
		lab._servo_slider(pg, "%s%d%s" % [e[0], i, sd], "%s · %s" % [seite, T.t(e[1])])


func seite_arm_gelenke(pg: Control) -> void:
	for e in [["ay", "Kamera-Arm schwenken"], ["ah", "Kamera-Arm heben"], ["ak", "Kamera-Arm knicken"]]:
		lab._servo_slider(pg, e[0], T.t(e[1]))


func auffrischen() -> void:
	if _w.is_empty() or lab == null or lab.bew == null:
		return
	var arm = lab.bew.arm
	for a in ARM:
		var b = _w.get("arm_" + a[0])
		if b != null and is_instance_valid(b):
			lab._paint_btn(b, (arm.art == "mulde" and a[0] == "mulde") or (arm.art == "auto" and arm.hebel == a[0]))
	for e in [["bx", arm.blick.x], ["by", arm.blick.y]]:
		var d: Dictionary = _w.get(e[0], {})
		if not d.is_empty() and is_instance_valid(d["sl"]):
			(d["sl"] as HSlider).set_value_no_signal(e[1])
			(d["val"] as Label).text = (d["fmt"] as Callable).call(e[1]).strip_edges()
	var l = _w.get("licht")
	if l != null and is_instance_valid(l):
		(l as CheckButton).set_pressed_no_signal(lab.model.licht_an)


static func servo_name(id: String) -> String:
	match id:
		"ay":
			return T.t("Kamera-Arm schwenken")
		"ah":
			return T.t("Kamera-Arm heben")
		"ak":
			return T.t("Kamera-Arm knicken")
	return T.t({"fk": "Fuss kippen", "fn": "Fuss seitlich neigen", "fd": "Fuss drehen"}.get(id.left(2), "Fuss")) + " " + str(int(id.substr(2, 1)) + 1) \
			+ " " + (T.t("links") if id.ends_with("l") else T.t("rechts"))


func zusatz_text() -> String:
	"""für die Zeile «was macht er»"""
	var bew = lab.bew
	var t := ""
	if bew.umklappen > 0.0:
		t = T.t("Umgefallen: die Beine klappen durch")
	elif bew.mode == "umdrehen":
		t = T.t("Dreht sich um")
	elif bew.hinweis(T) != "":
		t = bew.hinweis(T)
	elif bew.lage < 0.0:
		t = T.t("auf dem Rücken")
	return t


func dauer_text() -> String:
	return T.t("Hüfte und Knie: %d %% des Dauermoments") % int(round(float(lab.model.dauerlast_mittel) * 100.0))
