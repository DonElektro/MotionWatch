extends Node
## Geheime Höhle mit Roboter-Labor im Bergtal (Idee 48, Besitzer 30.11. / 20.12.2026): der Roboter, der aus der Höhle hinaus
## ins ganze Bergtal fährt. Ein Kind von hoehle_labor.gd (dort: Ort, Platte, Stein, Auswahl, Kamera-Flug).
##   * Gebaut wird er mit DERSELBEN Stelle wie im grossen Roboter-Labor (roboter_labor.gd roboter_bauen(): Modell, Bewegung,
##     Gang-KI, gespeicherte Form aus user://roboter_labor.json) - ein neues Modell dort (z. B. ein Fahrzeug mit Rädern) fährt
##     hier ohne Änderung mit. Die Liste der Modelle ist roboter_labor.gd modell_liste() (MODELLE).
##   * Physik in der Welt des Bergtals (sie hat sonst keine Körper): solange er fährt 120 Schritte pro Sekunde und 24
##     Löser-Durchgänge wie im Labor (danach wie vorher). Steht er im Labor, ist er eingefroren (keine Rechnung).
##   * Boden: ein mitwandernder Ausschnitt der Höhenkarte (HeightMapShape3D, 1 m Raster, PATCH_N × PATCH_N) unter dem Roboter -
##     «Leistung automatisch anpassen»: Physik und Gang-KI nur nahe am Boden um ihn herum, nichts weit weg. Die Reibung folgt
##     dem Untergrund (Bt.zone: Wiese, Fels, Geröll, Schnee …), die Gang-KI tastet den Boden wie im Labor ab.
##     Im Gang / in der Halle (innen) wird die Höhenkarte dort abgesenkt: dann tragen Boden und Wände der Höhle (hoehle_labor.gd).
##   * Steuerung: die Eingaben der Figur (W A S D / Pfeile / grüner Stick / Controller, explore.command → person.cmd): vor /
##     zurück und drehen. Kamera hinter dem Roboter (Maus / R1 + Stick drehen, Rad = Abstand).
##   * Tempo draussen (Besitzer 21.12.2026, seit Nr. sim-67 auch im Felsgang): ausserhalb der Halle fährt er schneller, ab Werk 10 × so schnell wie im Labor,
##     Regler 1 × … 10 × (TEMPO_MIN / TEMPO_MAX, gespeichert in user://hoehle_roboter.json), auch im Felsgang (Nr. sim-67, 29.12.2026); in der Halle immer 1 ×.
##     Die Gang-KI und die Physik rechnen dabei genau wie im Labor (gleiche Schritte, gleiche Kräfte); was sie in einem
##     Physik-Schritt vorwärts schaffen, schiebt «Schub» den ganzen Roboter zusätzlich (faktor − 1) × weiter, entlang seiner
##     Blickrichtung und dem Boden nach (alle Körper gleich: die Gelenke bleiben, wie sie sind). Folge: die Füsse gleiten etwas.
## Test: werkzeuge/hoehle_labor_test.gd.

const RL = preload("res://scripts/roboter_labor.gd")
const MODELL = preload("res://scripts/roboter_modell.gd")
const Bt = preload("res://scripts/bergtal.gd")
const Quality = preload("res://scripts/quality.gd")

const TICKS := 120
const PATCH_N := 33                    # samples (1 m) -> 32 m of ground round the robot
const PATCH_N_LITE := 25
const PATCH_NEU := 7.0                 # m from the middle of the patch: a new one
const TEMPO_MIN := 1.0                 # Besitzer 21.12.2026: draussen 1 × … 10 × so schnell wie im Labor, ab Werk 10 ×
const TEMPO_MAX := 10.0
const TEMPO_WERK := 10.0
const TEMPO_DATEI := "user://hoehle_roboter.json"
const SCHUB_MAX := 0.05                # m per physics step the robot itself may move forward (more: a jolt, no push)
const WAGEN_TAL_KMH := 15.0            # Wanderwagen, Mitfahren und Zugbügel: draussen im Bergtal höchstens so schnell (nur hier; im Labor bis 25)
const REIBUNG := {"rock": 0.9, "scree": 0.55, "snow": 0.35, "glacier": 0.3, "meadow": 0.75, "forest": 0.7, "moor": 0.5,
		"road": 0.85, "pass": 0.8}

var main
var hoehle                             # hoehle_labor.gd
var bt                                 # bergtal.gd
var holder: Node3D                     # under the valley node (valley coordinates)
var model = null
var bew = null
var anz = null
var ki = null
var variante := "8"
var gang := "ki"
var last_pose := "gerade"
var aktiv := false                     # driven: physics on
var start_xf := Transform3D()          # where it stands in the lab (world)
var eingabe := Vector2.ZERO            # (vor, rechts) from the figure's input
var trigger := Vector2.ZERO            # vehicles: (R2 gas, L2 brake / backwards), 0 … 1 (hoehle_labor.gd)
var manual := Vector3.ZERO             # (for the Gang-KI: like the lab)
var innen := true                      # in the cave (gang / hall): the height map is lowered there
var speed := 0.0
var _last_com := Vector3.ZERO
var _anz_t := 0.0
var _patch: StaticBody3D = null
var _shape: HeightMapShape3D = null
var _pm: PhysicsMaterial = null
var _patch_c := Vector2(INF, INF)
var _patch_innen := false
var _old_ticks := 30
var _old_iter := -1
var _cam_off := 0.0                    # turned by the player round the robot (rad)
var _cam_dist := 0.0
var _cam_p := Vector3.ZERO
var _cam_ok := false
var untergrund := ""
var tempo_draussen := TEMPO_WERK       # the owner's choice (Regler), 1 … 10
var _schub_com := Vector3.ZERO
var _schub_ok := false
var _quer := 0.5                       # m: wie breit er ist (beim Losfahren gemessen)
var groesse := 1.0               # 1× / 2× / 4× (Nr. sim-67, gespeichert)
var power := false                     # Power-Mode (startet immer aus)
var wagen_grund := ""                  # Wanderwagen: warum er das Letzte nicht getan hat (deutscher Text)
var _wagen_grund_t := 0.0              # s: so lange steht er schon da
var _wagen_zu := false                 # das Zelt wird eingepackt, danach wieder ankuppeln
var _wagen_text = null
var schub_summe := 0.0                 # m pushed so far (tests)


func _ready() -> void:
	tempo_draussen = tempo_lesen()
	groesse = groesse_lesen()


static func tempo_lesen() -> float:
	if not FileAccess.file_exists(TEMPO_DATEI):
		return TEMPO_WERK
	var d = JSON.parse_string(FileAccess.get_file_as_string(TEMPO_DATEI))
	if d is Dictionary and d.has("tempo_draussen"):
		return clampf(float(d["tempo_draussen"]), TEMPO_MIN, TEMPO_MAX)
	return TEMPO_WERK


static func groesse_lesen() -> float:
	var d = JSON.parse_string(FileAccess.get_file_as_string(TEMPO_DATEI)) if FileAccess.file_exists(TEMPO_DATEI) else null
	var v := float(d.get("groesse", 1.0)) if d is Dictionary else 1.0
	return v if v in MODELL.GROESSEN else 1.0


func set_groesse(v: float, speichern := true) -> void:
	"""gilt ab dem nächsten bauen()"""
	groesse = v if v in MODELL.GROESSEN else 1.0
	if speichern:
		_speichern()


func set_power(on: bool) -> void:
	power = on
	if gebaut():
		model.set_power(on)
		bew.set_power(on)


func springen() -> bool:
	return aktiv and gebaut() and bew.has_method("springen") and bew.springen()


func umriss() -> Vector3:
	"""Länge, Höhe und Breite, die er jetzt braucht (m), in seiner Blickrichtung"""
	if not gebaut():
		return Vector3.ZERO
	var fw := richtung()
	var lvl := Basis(fw, Vector3.UP, fw.cross(Vector3.UP))
	var box := AABB()
	var erst := true
	for b in model.bodies:
		for c in (b["rb"] as Node).get_children():
			if not (c is CollisionShape3D):
				continue
			var cs := c as CollisionShape3D
			var bb := Transform3D(lvl.inverse(), Vector3.ZERO) * cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
			box = bb if erst else box.merge(bb)
			erst = false
	var g := box.size
	if ist_fahrzeug():
		g.z = maxf(g.z, (float(model.bp["spur"]) + float(model.rad_b())) * float(model.g))
		if model.get("figur") != null:
			g.y = maxf(g.y, 1.85 * float(model.g))
	return g


func passt_in_gang(b: float, h: float) -> bool:
	var u := umriss()
	return u.z < b - 0.2 and u.y < h - 0.1


func _speichern() -> void:
	var fa := FileAccess.open(TEMPO_DATEI, FileAccess.WRITE)
	if fa != null:
		fa.store_string(JSON.stringify({"tempo_draussen": tempo_draussen, "groesse": groesse}))


func set_tempo(f: float, speichern := true) -> void:
	"""Regler «Tempo draussen» (1 × … 10 ×, ganze Schritte)"""
	tempo_draussen = clampf(roundf(f), TEMPO_MIN, TEMPO_MAX)
	if speichern:
		_speichern()


func faktor() -> float:
	"""wie viel mal so schnell wie im Labor er gerade fährt: in der Halle 1, im Gang und draussen der Regler. Fahrzeuge (Quad,
	Mover; Besitzer 21.12.2026 Nr. 46: echte Fahrdynamik) immer 1 × - sie fahren selbst schnell genug, ohne Schub"""
	if ist_fahrzeug() or ist_robi() or (ist_pro() and bew.rechnet_echt()):
		return 1.0
	return 1.0 if innen and not im_gang() else tempo_draussen


func im_gang() -> bool:
	"""ganz im Felsgang (der Übergang zur Halle zählt schon zur Halle: dort bremst er ab)"""
	return innen and gebaut() and hoehle != null and str(hoehle.roboter_raum(tal_pos())) == "gang"


func ist_fahrzeug() -> bool:
	return model != null and is_instance_valid(model) and model.get("fahrzeug") == true


func ist_pro() -> bool:
	"""der «Vierbeiner Pro» (Kamera-Arm, Licht, Umdrehen: pro_aktion)"""
	return model != null and is_instance_valid(model) and model.get("pro") == true and bew != null


func ist_robi() -> bool:
	"""Robi, der Zweibeiner: er hält sein Gleichgewicht selbst - ein Schub würde ihn umwerfen (faktor immer 1)"""
	return model != null and is_instance_valid(model) and model.get("robi") == true and bew != null


func pro_aktion(id: String) -> bool:
	"""arm | licht | umdrehen (Knöpfe der Roboter-Leiste, hoehle_labor.gd)"""
	if not ist_pro() or not aktiv:
		return false
	match id:
		"arm":
			var ids := ["normal", "hoch", "tief"]
			bew.arm.waehle(ids[(ids.find(bew.arm.hebel) + 1) % 3] if bew.arm.art == "auto" else "normal")
		"licht":
			model.set_licht(not model.licht_an)
		"umdrehen":
			bew.start_ablauf("drehen")
		_:
			return false
	return true


func ist_wagen() -> bool:
	return ist_fahrzeug() and str(model.art) == "wagen"


func wagen_aktion(id: String, wert = null) -> bool:
	"""fahrart | gangart | licht | camping | zelt | mast | mastbild | schwenk | neige | gepaeck (kg) | tempo (km/h) | los (Knöpfe der Roboter-Leiste,
	hoehle_labor.gd); ohne wert = das Nächste. false: wagen_grund sagt warum. Die Bremse fürs Zelt zieht und löst er hier selbst"""
	wagen_grund = ""
	_wagen_grund_t = 0.0
	if not ist_wagen() or not aktiv:
		return false
	var m = model
	var a = m.aufbau
	match id:
		"fahrart":
			var ids: Array = m.modi().map(func(x): return x[0])
			bew.stop()
			wagen_grund = m.set_modus(str(wert) if wert != null else str(ids[(ids.find(m.modus) + 1) % ids.size()]))
		"gangart":
			var gs: Array = m.gangarten().map(func(x): return x[0])
			m.set_gangart(str(wert) if wert != null else str(gs[(int(m.p["gangart"]) + 1) % gs.size()]))
		"tempo":
			m.set_param("v_fahrt" if m.modus != "buegel" else "v_" + str(m.fahrt.buegel.gangart), float(wert))
		"gepaeck":
			_wagen_laden(float(wert) if wert != null else (70.0 if float(m.p["last"]) < 70.0 and m.modus != "mitfahren" else 35.0))
		"los":
			if m.gekippt:
				_wagen_stellen(m.com(), richtung())
			elif m.angekuppelt:
				m.loslassen()
			else:
				m.ankuppeln()
				if not m.angekuppelt:
					wagen_grund = a.grund()
		"zelt":
			var auf: bool = bool(int(wert)) if wert != null else not a.zelt.auf
			if auf:
				bew.stop()
				m.set_feststell(true)
			if not a.setze("zelt", int(auf)):
				wagen_grund = a.grund()
				m.set_feststell(false)
			_wagen_zu = not auf and not a.zelt.zu()
		_:
			var w = wert
			if w == null:
				w = a.LICHT.ARTEN[(a.LICHT.ARTEN.find(a.licht.modus) + 1) % 3] if id == "licht" else (a.mast.stufe + 1) % 3 if id == "mast" else 1
			if not a.setze(id, w):
				wagen_grund = a.grund()
	return wagen_grund == ""


func _wagen_laden(kg: float) -> void:
	"""anderes Gepäck: er wird an Ort und Stelle neu gebaut"""
	if absf(model.tempo) > 0.15:
		wagen_grund = "Nur im Stand: zuerst anhalten."
		return
	if not model.aufbau.fahrbereit():
		wagen_grund = model.aufbau.grund()
		return
	var ort: Vector3 = model.com()
	var hin := richtung()
	model.set_param("last", kg)
	model.build(model.root_xf, {})
	_wagen_stellen(ort, hin)


func _wagen_stellen(ort: Vector3, hin: Vector3) -> void:
	"""hier (Welt) wieder auf die Räder, dem Hang nach geneigt; liegt der Hang quer (über 5°), schaut er danach hinunter, sonst kippte er
	gleich wieder"""
	var t: Vector3 = bt.V(ort)
	if hoehle != null and bool(hoehle.roboter_innen(t)):
		model.root_xf = Transform3D(Basis(Vector3.UP, atan2(-hin.z, hin.x)), Vector3(ort.x, start_xf.origin.y, ort.z))
	else:
		var h := func(d: Vector3) -> float:
			var q: Vector3 = bt.V(ort + d)
			return float(hoehle.hoehe_netz(q.x, q.z)) if hoehle != null else float(bt.H(q.x, q.z))
		var n := Vector3(h.call(Vector3(-0.6, 0, 0)) - h.call(Vector3(0.6, 0, 0)), 1.2, h.call(Vector3(0, 0, -0.6)) - h.call(Vector3(0, 0, 0.6))).normalized()
		if absf(n.dot(hin.cross(Vector3.UP))) > sin(deg_to_rad(5.0)):
			hin = Vector3(n.x, 0, n.z).normalized()
		var f := (hin - n * hin.dot(n)).normalized()
		model.root_xf = Transform3D(Basis(f, n, f.cross(n)), bt.W(Vector3(t.x, h.call(Vector3.ZERO), t.z)))
	model.place(true)
	_patch_neu(true)
	_schub_ok = false


func _wagen_tick() -> void:
	"""Licht «automatisch»: dunkel in der Höhle und nachts · draussen langsamer · nach dem Zelt Bremse los und wieder ankuppeln"""
	model.aufbau.licht.dunkel = innen or (main != null and main.has_method("is_dark") and bool(main.is_dark()))
	model.tempo_deckel = INF if innen else WAGEN_TAL_KMH
	_wagen_grund_t += 0.1
	if _wagen_grund_t > 6.0 or model.gekippt:
		wagen_grund = ""
	if model.feststell and model.aufbau.zelt.zu():
		model.set_feststell(false)
		if _wagen_zu:
			model.ankuppeln()
		_wagen_zu = false


func wagen_text() -> String:
	"""eine Zeile wie im Info-Feld des Labors: Fahrart, Tempo, zu steil, bremst vor der Kurve, Zelt, Akku - oder der letzte Grund"""
	if _wagen_text == null:
		_wagen_text = RL.FZ_WAGEN_SEITEN.new()
		_wagen_text.lab = self
	if wagen_grund != "":
		return _wagen_text.T.t(wagen_grund)
	return (_wagen_text.T.t("UMGEKIPPT") if model.gekippt else _wagen_text._deichsel_text()) + " · " + _wagen_text._akku_kurz()


func gebaut() -> bool:
	return model != null and is_instance_valid(model) and bool(model.built_ok)


func bauen(bt_, v: String, xf: Transform3D, g: String) -> void:
	"""den Roboter der Variante v im Labor hinstellen (eingefroren), Gangart g"""
	entfernen()
	bt = bt_
	variante = RL.variante_aus(v)
	holder = Node3D.new()
	holder.name = "hoehle_roboter"
	holder.top_level = true                           # the model places its joints in its own frame = the world (like in the lab)
	bt.tal.add_child(holder)
	holder.global_transform = Transform3D.IDENTITY
	var r: Dictionary = RL.roboter_bauen(variante, RL.speicher_lesen(), holder, self, false)
	model = r["model"]
	bew = r["bew"]
	anz = r["anz"]
	ki = r["ki"]
	last_pose = str(r["pose"])
	anz.visible = false                               # (the lab's overlays: not in the valley)
	RL.groesse_setzen(model, bew, anz, ki, groesse)
	model.space_rid = holder.get_world_3d().space
	start_xf = xf
	model.build(start_xf, {})
	bew.apply(bew.pose(last_pose))
	model.place(true)
	set_gang(g)
	set_power(power)
	_einfrieren(true)
	innen = true
	_cam_ok = false
	_cam_off = 0.0


func set_gang(g: String) -> void:
	var ids: Array = gaenge().map(func(x): return str(x[0]))
	gang = g if g in ids else str(bew.gang_werk()) if bew != null and bew.has_method("gang_werk") else ("ki" if "ki" in ids else (str(ids[0]) if not ids.is_empty() else "auto"))
	if bew != null:
		bew.gang = gang
		if bew.mode == "gang":
			bew.start_gang(gang)


func gaenge() -> Array:
	"""the gaits of the robot shown now (like roboter_labor.gd _gaenge())"""
	if bew == null:
		return RL.BEWEGUNG.GAENGE
	return bew.gaenge() if RL.ist_klassisch(variante) or RL.ist_fahrzeug(variante) else RL.BEWEGUNG.GAENGE


func entfernen() -> void:
	anhalten()
	if holder != null and is_instance_valid(holder):
		holder.queue_free()
	holder = null
	model = null
	bew = null
	anz = null
	ki = null
	_patch_weg()


func losfahren() -> void:
	"""Physik an: er fährt, wie man ihn steuert"""
	if not gebaut() or aktiv:
		return
	aktiv = true
	_old_ticks = Engine.physics_ticks_per_second
	Engine.physics_ticks_per_second = TICKS
	var sp: RID = model.space_rid
	if sp.is_valid():
		_old_iter = int(PhysicsServer3D.space_get_param(sp, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS))
		PhysicsServer3D.space_set_param(sp, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, MODELL.LOESER)
		MODELL.raum_werte(sp, 1.0 if ist_fahrzeug() else float(model.groesse))
	_einfrieren(false)
	model.build(model.root_xf, {})                    # fresh joints (frozen bodies lose theirs in the physics server)
	bew.apply(bew.pose(last_pose))
	model.place(true)
	_patch_neu(true)
	_last_com = model.com()
	_schub_ok = false
	_quer = umriss().z
	bew.gang = gang


func anhalten() -> void:
	"""Physik aus (Zahl der Schritte und Löser wie vorher)"""
	if not aktiv:
		return
	aktiv = false
	Engine.physics_ticks_per_second = _old_ticks
	if model != null and is_instance_valid(model) and model.space_rid.is_valid() and _old_iter > 0:
		PhysicsServer3D.space_set_param(model.space_rid, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, _old_iter)
		MODELL.raum_werte(model.space_rid, 1.0)
	eingabe = Vector2.ZERO
	trigger = Vector2.ZERO
	manual = Vector3.ZERO


func ins_labor() -> void:
	"""zurück ins Labor versetzt (Besitzer: er bleibt nicht draussen stehen): an seinen Platz, gerade, eingefroren"""
	anhalten()
	if not gebaut():
		return
	if ist_pro():
		bew.aufgestellt()
		model.set_licht(false)
	stop_all()
	model.root_xf = start_xf
	bew.apply(bew.pose(last_pose))
	model.place(true)
	_einfrieren(true)
	innen = true
	_patch_weg()
	_cam_ok = false


func _einfrieren(on: bool) -> void:
	if model == null:
		return
	for b in model.bodies:
		var rb: RigidBody3D = b["rb"]
		rb.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
		rb.freeze = on
		if not on:
			rb.linear_velocity = Vector3.ZERO
			rb.angular_velocity = Vector3.ZERO


# ---- what the Gang-KI asks its «labor» (roboter_ki_gang.gd: neu aufstellen) ------------------------------------------------
func stop_all() -> void:
	if bew != null:
		bew.stop()
	manual = Vector3.ZERO


func apply_pose(name: String, snap := false) -> void:
	if bew == null or (name == "ring" and not model.ring_ok()):
		return
	last_pose = name if name != "ring" else last_pose
	bew.mode = ""
	bew.goal = null
	bew.apply(bew.pose(name))
	if snap:
		model.place(true)


func _paint_btn(_b, _on) -> void:
	pass


# ---- every physics step (like roboter_labor.gd _physics_process) ----------------------------------------------------------
func _physics_process(dt: float) -> void:
	if not aktiv or not gebaut():
		return
	var c := Vector3(0.0, clampf(eingabe.x + trigger.x - trigger.y, -1.0, 1.0), clampf(-eingabe.y, -1.0, 1.0))
	if absf(c.y) < 0.08 and absf(c.z) < 0.08:
		c = Vector3.ZERO
	if c != Vector3.ZERO and bew.mode not in ["gang", "ring"]:
		if model.latch["state"] == "locked":
			bew.start_ring()
		else:
			bew.start_gang(bew.gang)
	_schub(c != Vector3.ZERO)
	manual = c
	bew.cmd = c
	if ist_fahrzeug():
		bew.bremse = trigger.y
	bew.keys = Vector2(clampf(c.z + c.x, -1.0, 1.0), c.y)
	ki.setze_befehl(Vector3(c.y, c.x, c.z))
	var dz: float = dt * float(model.zeit())             # (bigger robots: their clock runs slower, roboter_masse.gd)
	ki.step(dz)
	bew.step(dz)
	ki.vorne_neigen()
	model.step(dt)
	_boden_pruefen()


func _schub(an: bool) -> void:
	"""draussen (faktor > 1): was er seit dem letzten Schritt selbst vorwärts gekommen ist, (faktor − 1) × dazu - alle Körper
	gleich verschoben (die Gelenke bleiben), dem Boden nach (bergauf höher, bergab tiefer). Nur beim Fahren, nicht rückwärts
	aufschaukeln: nur der Anteil in Fahrtrichtung, nie ein Ruck (> SCHUB_MAX)"""
	var cp: Vector3 = model.com()
	var f := faktor()
	if an and _schub_ok and f > 1.01 and bt != null:
		var d := cp - _schub_com
		var fw := richtung()
		var vor := Vector3(d.x, 0.0, d.z).dot(fw)
		if absf(vor) < SCHUB_MAX and absf(vor) > 0.0:
			var s := fw * vor * (f - 1.0)
			var t0: Vector3 = bt.V(cp)
			var t1: Vector3 = bt.V(cp + s)
			var dy: float = (hoehle.hoehe_netz(t1.x, t1.z) - hoehle.hoehe_netz(t0.x, t0.z)) if hoehle != null else (bt.H(t1.x, t1.z) - bt.H(t0.x, t0.z))
			var gang_jetzt := im_gang()                      # Nr. sim-67: im Gang ebener Boden; nie durch eine Wand und nie bis in die Halle geschoben
			var frei: bool = hoehle == null or not bool(hoehle.roboter_innen(t1))
			if gang_jetzt:
				frei = str(hoehle.roboter_raum(t1)) == "gang" and bool(hoehle.gang_frei(t1, _quer * 0.5))
				dy = 0.0
			elif innen:
				frei = false
			if frei:
				s.y = dy
				for b in model.bodies:
					var rb: RigidBody3D = b["rb"]
					rb.global_position += s
				cp += s
				if ist_pro():
					bew.verschoben(s / float(model.g))
				schub_summe += Vector2(s.x, s.z).length()
	_schub_com = cp
	_schub_ok = true


func _boden_pruefen() -> void:
	"""every step: the patch must lie under it (a new one at once when it left it); fell it through (a gap at the edge of the
	patch, a hard jolt), it is put back onto the ground"""
	var p := tal_pos()
	if Vector2(p.x, p.z).distance_to(_patch_c) > PATCH_NEU or (hoehle != null and bool(hoehle.roboter_innen(p)) != _patch_innen):
		_patch_neu(true)
	if not innen and bt != null and p.y < bt.H(p.x, p.z) - 1.2:
		versetzen(Transform3D(richtung_basis(), bt.W(Vector3(p.x, bt.H(p.x, p.z), p.z))))


func richtung_basis() -> Basis:
	var f := richtung()
	return Basis(Vector3.UP, atan2(-f.z, f.x))


func versetzen(xf: Transform3D) -> void:
	"""den Roboter an einen anderen Ort stellen (Welt; die Physik läuft weiter) - der Boden unter ihm kommt gleich mit"""
	if not gebaut():
		return
	var t: Vector3 = bt.V(xf.origin) if bt != null else xf.origin
	if bt != null and not (hoehle != null and bool(hoehle.roboter_innen(t))):
		var r := laenge() * 0.6 + 0.2                   # on a slope: the highest ground under it, a little above (no foot in it)
		var top := -INF
		for i in range(13):
			var q := Vector2(t.x, t.z) + (Vector2.from_angle(TAU * float(i) / 12.0) * r if i > 0 else Vector2.ZERO)
			top = maxf(top, bt.H(q.x, q.y))
		xf.origin = bt.W(Vector3(t.x, top + 0.05, t.z))
	model.root_xf = xf
	if ist_pro():
		bew.aufgestellt()
		bew.apply(bew.pose("stehen"))
	model.place(true)
	_patch_neu(true)
	_schub_ok = false


func _process(dt: float) -> void:
	if not aktiv or not gebaut():
		return
	_anz_t -= dt
	if _anz_t <= 0.0:
		_anz_t = 0.1
		anz.goal = null
		anz.update_all()
		var cp: Vector3 = model.com()
		var dv := Vector2(cp.x - _last_com.x, cp.z - _last_com.z).length() / 0.1
		speed = lerpf(speed, dv, 0.3) if dv < 5.0 * groesse else speed
		_last_com = cp
		_patch_neu(false)
		if ist_wagen():
			_wagen_tick()


# ---- the ground: a patch of the height map under the robot -----------------------------------------------------------------
func tal_pos() -> Vector3:
	"""where the robot is (valley coordinates, centre of mass)"""
	if not gebaut() or bt == null:
		return Vector3.ZERO
	return bt.V(model.com())


func _patch_n() -> int:
	return PATCH_N_LITE if Quality.lite() else PATCH_N


func _patch_neu(immer: bool) -> void:
	if bt == null or not gebaut():
		return
	var p := tal_pos()
	var q := Vector2(p.x, p.z)
	innen = hoehle != null and bool(hoehle.roboter_innen(p))
	if not immer and q.distance_to(_patch_c) < PATCH_NEU and innen == _patch_innen and _patch != null:
		return
	var n := _patch_n()
	var c := Vector2(roundf(q.x), roundf(q.y))
	var half := (n - 1) / 2
	var data := PackedFloat32Array()
	data.resize(n * n)
	var lo := INF
	var hi := -INF
	for j in range(n):
		for i in range(n):
			var x := c.x + float(i - half)
			var z := c.y + float(j - half)
			var h: float = hoehle.hoehe_netz(x, z) if hoehle != null else bt.H(x, z)
			if hoehle != null:
				h = float(hoehle.boden_fuer_roboter(x, z, h, innen))
			data[j * n + i] = h
			lo = minf(lo, h)
			hi = maxf(hi, h)
	if _patch == null or not is_instance_valid(_patch):
		_patch = StaticBody3D.new()
		_patch.name = "hoehle_boden"
		_patch.collision_layer = MODELL.LAYER_GELAENDE
		_patch.collision_mask = 0
		_pm = PhysicsMaterial.new()
		_pm.friction = 0.75
		_patch.physics_material_override = _pm
		var cs := CollisionShape3D.new()
		_shape = HeightMapShape3D.new()
		cs.shape = _shape
		_patch.add_child(cs)
		bt.tal.add_child(_patch)
	_shape.map_width = n
	_shape.map_depth = n
	_shape.map_data = data
	_patch.position = Vector3(c.x, 0.0, c.y)
	_patch_c = c
	_patch_innen = innen
	untergrund = "hoehle" if innen else str(Bt.zone(q.x, q.y))
	_pm.friction = float(REIBUNG.get(untergrund, 0.8 if innen else 0.75))
	_patch.set_meta("boden", untergrund)               # Fahrzeuge: Haftung, Rollwiderstand, Einsinken je Boden (roboter_fahrzeug_modell.gd)


func _patch_weg() -> void:
	if _patch != null and is_instance_valid(_patch):
		_patch.queue_free()
	_patch = null
	_shape = null
	_patch_c = Vector2(INF, INF)


# ---- the camera behind the robot ---------------------------------------------------------------------------------------------
func richtung() -> Vector3:
	"""where the robot looks (world, flat)"""
	if ist_wagen() and gebaut():                      # (the camera on the mast turns: at the drawbar the hiker leads, else the wagon)
		var wf: Vector3 = (model.figur_xf() if model.fahrt == null else model.body_xf()).basis.x
		wf.y = 0.0
		return wf.normalized() if wf.length() > 0.01 else start_xf.basis.x
	if (ist_pro() or ist_robi()) and gebaut():        # (its camera looks around: the body tells where it goes)
		var bf: Vector3 = model.body_xf().basis.x
		bf.y = 0.0
		return bf.normalized() if bf.length() > 0.01 else start_xf.basis.x
	if not gebaut() or model.robot_cam == null or not is_instance_valid(model.robot_cam):
		return start_xf.basis.x
	var f: Vector3 = -(model.robot_cam as Node3D).global_transform.basis.z
	f.y = 0.0
	return f.normalized() if f.length() > 0.01 else start_xf.basis.x


func laenge() -> float:
	"""about how long the robot is (m)"""
	if not gebaut():
		return 1.0
	if ist_wagen():                                   # (one body: with the hiker he is longer)
		return float(model.pitch_len()) * float(model.g)
	var lo := Vector3(INF, INF, INF)
	var hi := -lo
	for b in model.bodies:
		var p: Vector3 = (b["rb"] as RigidBody3D).global_position
		lo = lo.min(p)
		hi = hi.max(p)
	return clampf(Vector2(hi.x - lo.x, hi.z - lo.z).length(), 0.3 * groesse, 4.0 * groesse)


func kamera(cam: Camera3D, dt: float, d_or: float, d_pi: float, d_di: float, pitch: float, klemmen: Callable) -> void:
	"""chase camera: behind the robot, a little above; the player turns it (mouse / R1 + stick) and zooms (wheel)"""
	if not gebaut():
		return
	var g := laenge()
	if _cam_dist <= 0.0:
		_cam_dist = 1.4 + g * 1.3
	_cam_dist = clampf(_cam_dist + d_di * 0.6 * sqrt(groesse), 0.8, 14.0 * sqrt(groesse))
	_cam_off = wrapf(_cam_off + d_or, -PI, PI)
	if absf(eingabe.x) > 0.2 and absf(d_or) < 0.0001:
		_cam_off = lerpf(_cam_off, 0.0, clampf(dt * 0.6, 0.0, 1.0))   # driving: slowly back behind it
	var ziel: Vector3 = model.com() + Vector3(0, 0.12 + g * 0.12, 0)
	var fw := richtung().rotated(Vector3.UP, _cam_off)
	var steil := clampf(pitch + d_pi, 0.12, 1.2)
	var want := ziel - fw * _cam_dist * cos(steil) + Vector3(0, _cam_dist * sin(steil) + 0.2, 0)
	if klemmen.is_valid():
		want = klemmen.call(want, ziel)
	_cam_p = want if not _cam_ok else _cam_p.lerp(want, clampf(dt * 5.0, 0.0, 1.0))
	_cam_ok = true
	main.view_mode = 0
	cam.fov = 62.0
	cam.near = 0.03
	cam.global_position = _cam_p
	if _cam_p.distance_to(ziel) > 0.05:
		cam.look_at(ziel, Vector3.UP)


func info() -> Dictionary:
	var p := tal_pos()
	return {"gebaut": gebaut(), "aktiv": aktiv, "faktor": faktor(), "tempo_draussen": tempo_draussen, "groesse": groesse, "power": power, "variante": variante, "gang": gang, "innen": innen, "untergrund": untergrund,
			"tempo": snappedf(speed, 0.01), "x": snappedf(p.x, 0.01), "y": snappedf(p.y, 0.01), "z": snappedf(p.z, 0.01),
			"ticks": Engine.physics_ticks_per_second, "patch": _patch != null}
