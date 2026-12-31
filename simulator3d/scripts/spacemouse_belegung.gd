extends RefCounted
## SpaceMouse Pro: was die Tasten tun (Freigabe Nr. sim-55). Drei Belegungen: «ansicht» (überall ausserhalb des Labors), «laufroboter» und
## «fahrzeug» (Roboter-Labor, von selbst je nach Modell). spacemouse.gd entscheidet, wann eine Taste gilt, hier steht nur, was sie auslöst.
##   * Platz = Name der Taste, «F_lang» / «R_lang» = lange gedrückt. MENU (wechseln, lang: Bild ein / aus) und ESC (Stopp) sind fest.
##   * ALT, CTRL, SHIFT: kurz = ihr Platz hier, halten und die Kappe bewegen = Kopf / Fahren / Körper (spacemouse.gd stick()).
##   * Eigenes steht in main.sm_tasten {Belegung: {Platz: Funktion}}, nur was vom Standard abweicht («» = nichts).
##   * Gruppen (Nr. sim-76): 1 und 2 = Bewegung, 3 und 4 = Können, rechter Block = Ansicht, linker Block = Umschalten, ESC = Stopp. Seltenes liegt
##     auf langem Drücken (1 neu aufstellen, 2 vorherige Gangart, 4 Grösse). Als Spielfigur: spacemouse_spiel.gd rolle().
## Test: werkzeuge/spacemouse_test.gd.

const T = preload("res://scripts/i18n.gd")
const BELEGUNGEN := [["ansicht", "Ansicht"], ["laufroboter", "Laufroboter"], ["fahrzeug", "Fahrzeug"]]
const PLAETZE := ["1", "1_lang", "2", "2_lang", "3", "3_lang", "4", "4_lang", "T", "F", "F_lang", "R", "R_lang", "ROLL", "ROT", "FIT", "ALT", "CTRL", "SHIFT"]
const STANDARD := {
	"ansicht": {"FIT": "zurueck", "T": "oben", "F": "vorne", "F_lang": "hinten", "R": "rechts", "R_lang": "links", "ROLL": "drehen90", "ROT": "sperre",
		"1": "licht", "2": "ir", "3": "foto", "4": "folgen", "ALT": "wechsel"},
	"laufroboter": {"FIT": "zurueck", "T": "oben", "F": "frei", "R": "seite", "ROLL": "robokamera", "ROT": "sperre",
		"1": "gehen", "1_lang": "neu", "2": "gang", "2_lang": "gang_zurueck", "3": "spezial", "4": "power", "4_lang": "groesse", "ALT": "pause"},
	"fahrzeug": {"FIT": "zurueck", "T": "oben", "F": "frei", "R": "seite", "ROLL": "robokamera", "ROT": "sperre",
		"1": "tempo_tief", "1_lang": "neu", "2": "tempo_hoch", "2_lang": "gang_zurueck", "3": "gang", "4": "power", "4_lang": "groesse", "ALT": "pause", "CTRL": "spezial", "SHIFT": "turbo"}}
# [Kennung, Name] je Belegung, in der Reihenfolge der Liste im Fenster
const FUNKTIONEN := {
	"ansicht": [["zurueck", "Ansicht zurück"], ["oben", "Von oben"], ["vorne", "Von vorne"], ["hinten", "Von hinten"], ["rechts", "Von rechts"], ["links", "Von links"],
		["drehen90", "Um 90° drehen"], ["sperre", "Drehen sperren"], ["wechsel", "Kopfkamera"], ["licht", "Licht"], ["ir", "IR-Licht"], ["foto", "Foto"], ["folgen", "Folgen"],
		["mitte", "Kopf zur Mitte"], ["stange_hoch", "Stange höher"], ["stange_tief", "Stange tiefer"]],
	"laufroboter": [["zurueck", "Ansicht zurück"], ["oben", "Von oben"], ["seite", "Von der Seite"], ["frei", "Freie Ansicht"], ["robokamera", "Roboter-Kamera"], ["sperre", "Drehen sperren"],
		["power", "Power-Mode"], ["spezial", "Spezialkönnen"], ["groesse", "Grösse 1 × / 2 × / 4 ×"], ["gehen", "Gehen ein / aus"], ["gang", "Nächste Gangart"], ["gang_zurueck", "Vorherige Gangart"], ["koerper", "Körper verschieben"], ["neu", "Neu aufstellen"], ["pause", "Pause"],
		["stange_hoch", "Kamera-Arm höher"], ["stange_tief", "Kamera-Arm tiefer"]],
	"fahrzeug": [["zurueck", "Ansicht zurück"], ["oben", "Von oben"], ["seite", "Von der Seite"], ["frei", "Freie Ansicht"], ["robokamera", "Roboter-Kamera"], ["sperre", "Drehen sperren"],
		["power", "Power-Mode"], ["turbo", "Turbo"], ["spezial", "Springen"], ["groesse", "Grösse 1 × / 2 × / 4 ×"], ["gang", "Nächste Lenkart"], ["gang_zurueck", "Vorherige Lenkart"], ["tempo_hoch", "Tempo höher"], ["tempo_tief", "Tempo tiefer"], ["neu", "Neu hinstellen"], ["pause", "Pause"]]}
const HALTEN := ["stange_hoch", "stange_tief"]      # wirken, solange die Taste gedrückt ist

var sm                                   # spacemouse.gd
var main


# ---- Belegung -------------------------------------------------------------------------------------------------------------
static func gibt_es(bel: String, f: String) -> bool:
	return FUNKTIONEN.has(bel) and FUNKTIONEN[bel].any(func(x): return x[0] == f)


func funktion(bel: String, platz: String) -> String:
	"""die Funktion auf diesem Platz, «» = nichts; Unbekanntes in den Einstellungen gilt als Standard"""
	var e = main.sm_tasten.get(bel)
	if typeof(e) == TYPE_DICTIONARY and e.has(platz) and (str(e[platz]) == "" or gibt_es(bel, str(e[platz]))):
		return str(e[platz])
	return str(STANDARD[bel].get(platz, ""))


func setze(bel: String, platz: String, f: String) -> void:
	if not STANDARD.has(bel) or not platz in PLAETZE or not (f == "" or gibt_es(bel, f)):
		return
	var alle: Dictionary = main.sm_tasten.duplicate(true)
	var e: Dictionary = alle[bel] if typeof(alle.get(bel)) == TYPE_DICTIONARY else {}
	if f == str(STANDARD[bel].get(platz, "")):
		e.erase(platz)
	else:
		e[platz] = f
	alle[bel] = e
	if e.is_empty():
		alle.erase(bel)
	main.sm_tasten = alle
	main._settings_dirty = true


func zurueck_auf_standard(bel: String) -> void:
	var alle: Dictionary = main.sm_tasten.duplicate(true)
	alle.erase(bel)
	main.sm_tasten = alle
	main._settings_dirty = true


func name_von(bel: String, f: String) -> String:
	for x in FUNKTIONEN.get(bel, []):
		if x[0] == f:
			return T.t(x[1])
	return ""


func hat_lang(bel: String, taste: String) -> bool:
	return funktion(bel, taste + "_lang") != "" if (taste + "_lang") in PLAETZE else false


# ---- auslösen -------------------------------------------------------------------------------------------------------------
func tun(f: String) -> void:
	"""eine Funktion einmal; HALTEN läuft über halten()"""
	var l = sm.labor()
	match f:
		"":
			return
		"stange_hoch", "stange_tief":                             # auf ALT, CTRL, SHIFT: ein Schritt, sonst halten()
			halten(f, 0.25)
		"zurueck":
			sm.zurueck()
		"sperre":
			sm.sperre = not sm.sperre
			sm.zeigen(T.t("Drehen gesperrt, nur schieben") if sm.sperre else T.t("Drehen wieder frei"), 2.0)
		_:
			if l != null:
				_labor(l, f)
			else:
				_welt(f)


func halten(f: String, dt: float) -> void:
	var d := 1.0 if f == "stange_hoch" else -1.0
	if f in HALTEN:
		stange(d * dt)


func stange(weg: float) -> void:
	"""die Stange mit dem Kamerakopf (0,8 m/s), im Labor der Kamera-Arm des Vierbeiners Pro"""
	var l = sm.labor()
	if l == null:
		main.set_mast(main.mast_h + weg * 0.8)
	elif l.pro() and l.bew != null and l.bew.arm != null:
		l.bew.arm.hoeher(weg * 45.0)
		l.pro_seiten.auffrischen()


func _labor(l, f: String) -> void:
	match f:
		"oben", "seite", "frei":
			l.set_view(f)
		"vorne", "hinten", "rechts", "links":                    # Belegung «Ansicht» von Hand gewählt (MENU)
			l.set_view("frei")
			l.follow = true
			l._paint_toggles()
			l.pitch = 12.0
			l.yaw = _labor_yaw(l) + {"vorne": 0.0, "hinten": 180.0, "rechts": -90.0, "links": 90.0}[f]
		"drehen90":
			if l.view != "frei":
				l.set_view("frei")
			l.yaw = wrapf(l.yaw + 90.0, -180.0, 180.0)
		"robokamera", "wechsel":
			l.set_view("frei" if l.view == "roboter" else "roboter")
		"pause":
			l.set_paused(not l.paused)
			sm.zeigen(T.t("Pause") if l.paused else T.t("Weiter"), 1.5)
		"gehen":
			if l.bew.mode in ["gang", "ring"]:
				l.stop_all()
			elif l.model.latch["state"] == "locked":
				l.bew.start_ring()
			else:
				l.steu._k_ende()
				l.start_gang(l.bew.gang)
			l._paint_gang()
		"power":
			l.set_power(not l.power)
			l.melde(T.t("Power-Mode ein") if l.power else T.t("Power-Mode aus"))
		"spezial":
			if not l.fahrzeug() or l.fz_koennen():             # (der Wanderwagen nicht)
				l.spezial()
		"turbo":
			l.turbo()
		"groesse":
			l.groesse_weiter()
		"gang":
			l.steu.aktion("gang_weiter")
		"gang_zurueck", "koerper", "neu", "tempo_hoch", "tempo_tief":
			l.steu.aktion(f)
		"licht", "mitte" when l.pro():
			l.pro_seiten.aktion("licht" if f == "licht" else "blick_mitte")
		"mitte" when l.robi():
			l.pro_seiten.aktion("blick_mitte")
		"licht", "ir", "foto", "folgen", "mitte":
			_welt(f)


static func _labor_yaw(l) -> float:
	"""° yaw der Labor-Kamera genau vor dem Roboter (er schaut entlang der x-Achse seines Körpers)"""
	var v: Vector3 = l.model.body_xf().basis.x if l.model.has_method("body_xf") else l.model.segment_xf(0).basis.x
	return rad_to_deg(atan2(v.x, v.z))


func _welt(f: String) -> void:
	match f:
		"licht":
			_pad("light")
		"ir":
			_pad("ir")
		"foto":
			_pad("photo")
		"folgen":
			_pad("follow")
		"mitte":
			_pad("center")
		"wechsel":
			var ex = main.get("explore")
			if ex != null and ex.on and not ex.fly:              # beim Erkunden: Fahrersicht / Ich-Sicht und zurück
				ex.view = "chase" if ex.view == "driver" else "driver"
				ex.orbit = 0.0
				ex.auto_top = false
			else:
				_pad("swap")
		_:
			_blick(f)


func _pad(akt: String) -> void:
	if main.padmap != null:
		main.padmap.do_sim(akt)


func _blick(f: String) -> void:
	"""die Ansicht auf das richten, was gerade gesteuert wird: MoveEye / Rover, Figur oder Roboter in der Höhle"""
	var ex = main.get("explore")
	var w: float = {"hinten": 0.0, "rechts": PI / 2.0, "vorne": PI, "links": -PI / 2.0}.get(f, 0.0)     # um das Ziel, 0 = dahinter
	var h = sm.hoehlen_roboter()
	if h != null:
		if f == "oben":
			sm.zeigen(T.t("Von oben geht beim Roboter in der Höhle nicht."), 2.5)
		else:
			h._cam_off = wrapf(h._cam_off + PI / 2.0, -PI, PI) if f == "drehen90" else wrapf(w, -PI, PI)
		return
	if ex != null and ex.on and not ex.fly:
		ex.auto_top = false
		if f == "oben":
			ex.view = "top"
			ex.queue_redraw()
			return
		ex.view = "chase"
		ex.queue_redraw()
		if f == "drehen90":
			ex.orbit += PI / 2.0
		elif ex.person_on():
			ex.person.regie.hinter_figur()
			ex.orbit += w
		else:
			ex.orbit = w
		return
	var ziel: Vector3 = main.rig.global_position + Vector3(0, clampf(float(main.mast_h) * 0.6, 0.5, 2.0), 0)
	var gier: float = main.rig.rotation.y
	var cam: Camera3D = main.view_cam
	if f == "drehen90":
		var ab := cam.global_position - ziel
		if main.view_mode != 0 or ab.length() > 40.0 or Vector2(ab.x, ab.z).length() < 0.5:     # weit weg oder von oben: auf der Stelle drehen
			_flug(Transform3D(Basis(Vector3.UP, PI / 2.0) * cam.global_transform.basis, cam.global_position))
		else:
			var p := ziel + ab.rotated(Vector3.UP, PI / 2.0)
			p.y = maxf(p.y, main.ground_y(p.x, p.z) + 0.4)
			_flug(Transform3D(Basis(), p).looking_at(ziel, Vector3.UP))
		return
	if f == "oben":
		_flug(Transform3D(Basis(), ziel + Vector3(0, 14.0, 0)).looking_at(ziel, Vector3(-sin(gier), 0, -cos(gier))))
		return
	var q := ziel + Vector3(sin(gier + w), 0, cos(gier + w)) * 6.0 + Vector3(0, 1.0, 0)
	q.y = maxf(q.y, main.ground_y(q.x, q.z) + 0.4)
	_flug(Transform3D(Basis(), q).looking_at(ziel, Vector3.UP))


func _flug(to: Transform3D) -> void:
	"""weich hin, wie main._view_preset"""
	main.set_view(0)
	main.follow = false
	if main.fly_tw != null:
		main.fly_tw.kill()
	var cam: Camera3D = main.view_cam
	var start := cam.global_transform.orthonormalized()
	main.fly_tw = main.create_tween()
	main.fly_tw.tween_method(func(k: float): cam.global_transform = start.interpolate_with(to, k), 0.0, 1.0, 0.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
