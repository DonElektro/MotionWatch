extends SceneTree
## Test «Das Hospiz» – selbst gehen und öffnen (hospiz_wege.gd, Besitzer 24.12.2026: H1, H3, H4): echte Welt (Bergtal), ohne Bild.
##   cd simulator3d && HOME=/tmp/<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/hospiz_wege_test.gd" -- --no-update --no-tour
## CI: --fixed-fps 30
## (fester Takt: 30 Bilder je Spielsekunde wie auf einem Gerät, sonst rechnet der Test ohne Bild mit grossen Sprüngen)
## Nur mit einem Test-HOME unter /tmp (legt dort ein Test-Passwort an, nie im user:// des Besitzers).
## Geprüft: 1. Browser-Simulator: der ganze Ablauf (Karten, Knöpfe, Ansicht) ist genau der von vorher
##   (werkzeuge/hospiz_browser_stand.json, aufgenommen mit Sim 3.134.0 vor dieser Änderung, mit Nr. sim-41 kam im Pausenmenü nur «Pflanzen im Spiel» dazu, mit Nr. sim-62 die gemeinsame Pause; neu aufnehmen: -- --stand=DATEI).
## 2. H3: Maggie läuft voraus, wartet; Esc / × zurück zur Wahl; Pause; ganz bis zur Hütte gehen; «Beim Lager bleiben».
## 3. H4: Räder mit Tastatur, Finger (Knöpfe) und Controller (padmap.gd), falsch / richtig, Karte als Hilfe, «×», hochkant.
## 4. H1: durch Halle und Gaststube zum Haken laufen; die Wände halten; Kamera nie in der Wand / über der Decke; die
##   Lichter führen; Lite: nie mehr als ein Licht; danach Türen, Lichter, Kamera und Ansicht wie vorher.
## Ende: «Hospiz-Wege-Test OK» oder «SCRIPT ERROR: Hospiz-Wege-Test: …».

const PW := "test-hospiz-wege-1234"      # nur im Test-HOME
const STAND := "../werkzeuge/hospiz_browser_stand.json"

var errs: Array = []
var m = null
var h = null
var w = null
var nur := ""
var teile := ["browser", "spur"]          # der Rest («kasten», «hospiz», «lite»): hospiz_wege_haus_test.gd (31.12.2026 geteilt, die Zeit reichte auf vollen Rechnern nicht)


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await process_frame
		t += root.get_process_delta_time()
	return cond.call()


func _taste(code: int) -> void:
	for p in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = code
		ev.physical_keycode = code
		ev.pressed = p
		Input.parse_input_event(ev)
		await process_frame
		await process_frame


func _texte(n: Node, out: Array) -> void:
	if n is Label or n is Button:
		out.append(n.get_class() + ": " + str(n.text))
	elif n is LineEdit:
		out.append("LineEdit: " + str(n.placeholder_text))
	for c in n.get_children():
		_texte(c, out)


func _knopf(n: Node, t: String) -> Button:
	if n == null or not is_instance_valid(n):
		return null
	if n is Button and ((n as Button).text == t or str(n.name) == t):
		return n
	for c in n.get_children():
		var b := _knopf(c, t)
		if b != null:
			return b
	return null


func _druck(t: String, wo: Node = null) -> bool:
	var b := _knopf(wo if wo != null else h._card, t)
	pruef(b != null, "Knopf «%s» ist da" % t)
	if b != null:
		b.pressed.emit()
	return b != null


func _striche() -> void:
	"""draw_line zeichnet auf dem Simulator-PC nichts (Intel HD 4600, Mesa): beim Gehen nur draw_polyline"""
	for f in ["erkunden_touch", "erkunden_sachen", "erkunden_begleiter", "explore"]:
		pruef(FileAccess.get_file_as_string("res://scripts/%s.gd" % f).count("draw_line(") == 0, "%s.gd: keine Striche mit draw_line" % f)


func _start() -> bool:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(1.0)
	h = m.horror
	w = h.get("wege")
	pruef(bool(h.set_password(PW)["ok"]) and h.may_play(), "Test-Passwort, entsperrt")
	m.kids_on = false
	m.reduce_motion = "aus"                                 # (sonst laufen die Filme von hospiz_filme.gd nicht)
	h.command({"do": "start", "chapter": 1, "strength": 0.0, "end": "offen"})
	var ok: bool = await _bis(func(): return h.running and str(h.phase) == "intro", 90.0)
	pruef(ok, "Nacht 1 bereit")
	return ok


# =======================================================================================================================
# 1. der Browser-Simulator: Ablauf aufnehmen (geht auch mit dem Stand vor dieser Änderung)
# =======================================================================================================================
func _browser() -> Array:
	var out: Array = []
	var bild := func(nm: String):
		var L: Array = []
		if h._card != null and is_instance_valid(h._card):
			_texte(h._card, L)
		var code := str(h.raetsel._part("k2").get("code", "????"))
		L = L.map(func(z): return str(z).replace(code, "<CODE>"))
		var c: Camera3D = m.view_cam
		out.append({"bild": nm, "phase": str(h.phase), "raetsel": str(h.raetsel.active), "karte": L, "zu_fuss": bool(h.spiel._geht()),
				"fov": snappedf(c.fov, 0.1), "sicht_fest": c.global_transform.is_equal_approx(_sicht0),
				"kinder": h._root.get_child_count() if h._root != null and is_instance_valid(h._root) else -1,
				"huette": h._hut.get_child_count() if h._hut != null and is_instance_valid(h._hut) else -1,
				"ebene": h._ui.get_children().filter(func(n): return n is CanvasItem and n.visible and n.name != "blinki_sagt").map(func(n): return n.get_class())})
	_sicht0 = m.view_cam.global_transform
	h._night_go()
	h._morning()
	await _warte(0.3)
	bild.call("morgen 1: raetsel k1")
	h.raetsel._found()
	bild.call("gefunden")
	h.raetsel._done()
	bild.call("morgenkarte 1")
	h._choose("d1", "stay")
	bild.call("beim lager")
	h._morning_card()
	h._choose("d1", "follow")
	await _warte(0.3)
	bild.call("der spur folgen")
	h.begin(2)
	await _warte(0.3)
	h._night_go()
	h._morning()
	await _warte(0.3)
	bild.call("morgen 2: raetsel k2")
	h.raetsel._hint()
	bild.call("k2 hinweis")
	h._set_pause(true)
	bild.call("pause")
	h._set_pause(false)
	h.raetsel._try("k2", h.raetsel._solution("k2"))
	await _warte(0.3)
	bild.call("kasten offen")
	h.raetsel._done()
	bild.call("morgenkarte 2")
	h._choose("d2", "back")
	await _bis(func(): return str(h.raetsel.active) == "k3", 5.0)
	await _warte(0.3)
	bild.call("abend 3: raetsel k3")
	h.raetsel._try("k3", h.raetsel._solution("k3"))
	await _warte(0.3)
	bild.call("hospiz offen")
	h.raetsel._done()
	bild.call("intro 3")
	return out


var _sicht0 := Transform3D()


func _aufnahme(datei: String) -> void:
	Engine.set_meta("hospiz_wie_web", true)
	if await _start():
		var f := FileAccess.open(datei, FileAccess.WRITE)
		f.store_string(JSON.stringify(await _browser(), " ", false) + "\n")
		f.close()
		print("Stand geschrieben: ", datei)
	_ende()


# =======================================================================================================================
func _lauf() -> void:
	var data := OS.get_user_data_dir()
	if not (data.begins_with("/tmp/") or OS.get_environment("HOME").begins_with("/tmp/")):
		push_error("Hospiz-Wege-Test: nur mit einem Test-HOME unter /tmp (jetzt: %s)" % data)
		quit(1)
		return
	DirAccess.remove_absolute(data.path_join("bergtal_horror.json"))
	DirAccess.remove_absolute(data.path_join("erkunden_tasten.json"))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--stand="):
			await _aufnahme(a.trim_prefix("--stand="))
			return
		if a.begins_with("--nur="):                          # beim Entwickeln: nur ein Teil (ohne den Browser-Vergleich)
			nur = a.trim_prefix("--nur=")
			teile = [nur] if nur != "hospiz" else ["hospiz", "lite"]
	_striche()
	Engine.set_meta("hospiz_wie_web", true)
	if not await _start():
		_ende()
		return
	if "browser" in teile:
		await _browser_pruefen()
	Engine.remove_meta("hospiz_wie_web")
	pruef(w.an(), "PC / Handy-App: hospiz_wege.gd ist an")
	h.command({"do": "start", "chapter": 1, "strength": 0.0})
	await _bis(func(): return h.filme.laeuft(), 60.0)
	pruef(h.filme.laeuft() and h._card == null and str(w.modus) == "", "Nacht 1: zuerst der Film «Ankunft»")
	h.filme.ueberspringen()
	pruef(not h.filme.laeuft() and h._card != null, "danach die Karte der ersten Nacht")
	if "spur" in teile:
		await _spur()
	if "kasten" in teile:
		if not "spur" in teile:
			h.begin(2)
			await _warte(0.5)
		await _kasten()
	if "hospiz" in teile:
		if not "kasten" in teile:
			h.begin(2)
			await _warte(0.5)
		await _hospiz(false)
	if "lite" in teile:
		await _hospiz(true)
	_ende()


func _browser_pruefen() -> void:
	pruef(not w.an(), "Browser: hospiz_wege.gd ist aus")
	var ist: Array = JSON.parse_string(JSON.stringify(await _browser()))
	var soll = JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join(STAND)))
	pruef(soll is Array and (soll as Array).size() == ist.size(), "Browser: gleich viele Schritte (%d)" % ist.size())
	if soll is Array:
		for i in range(mini(ist.size(), soll.size())):
			pruef(JSON.stringify(ist[i]) == JSON.stringify(soll[i]), "Browser unverändert: %s" % str(soll[i]["bild"]))
			if JSON.stringify(ist[i]) != JSON.stringify(soll[i]):
				print("   soll ", JSON.stringify(soll[i]), "\n   ist  ", JSON.stringify(ist[i]))
	pruef(str(w.modus) == "" and w._knoten.is_empty() and w._sicht.is_empty(), "Browser: nichts von hospiz_wege.gd gebaut")
	h.stop()


# ---- H3 ------------------------------------------------------------------------------------------------------------------
func _gehe(ziele: Array, secs: float, fertig: Callable, jedes: Callable = Callable()) -> bool:
	"""die Figur mit dem Stick (Weltrichtung über explore_person._test) zu Zielen laufen lassen, nie versetzen"""
	var p = m.explore.person
	var t := 0.0
	var i := 0
	while t < secs:
		t += root.get_process_delta_time()
		if fertig.call():
			p._test = {}
			return true
		var q: Vector3 = p.figur.pos()
		var z: Vector3 = ziele[i]
		if Vector2(z.x - q.x, z.z - q.z).length() < 0.45 and i < ziele.size() - 1:
			i += 1
			z = ziele[i]
		p.actor.heading = rotate_toward(float(p.actor.heading), atan2(-(z.x - q.x), -(z.z - q.z)), 0.2)
		p.test_walk(Vector2(1, 0), 0.5, false)
		if jedes.is_valid():
			jedes.call()
		await process_frame
	p._test = {}
	return fertig.call()


func _spur() -> void:
	print("---- H3 der Spur folgen")
	h._night_go()
	await _erste_bilder("Nacht", func(): h.spiel.zu_fuss(true), 0)
	await _erste_bilder("Nacht, langsamer PC", func(): h.spiel.zu_fuss(true), 180)
	h.spiel.zu_fuss(true)                                    # nachts mit «Erkunden»: dieselbe Ordnung, ohne die Leiste der Wege
	await _bis(func(): return w._hund() != null and w._hund().bereit(), 10.0)
	pruef(h._hud_bilder.is_visible_in_tree(), "nachts: die zwei Bilder von MoveEye sind da")
	await _nichts_ueberdeckt("Nacht", false)
	await _drehen("Nacht", 0)
	await _drehen("Nacht, 3 Bilder pro Sekunde", 330)
	h.spiel.zu_fuss(false)
	await _warte(0.3)
	pruef(not m.explore.person.leisten_haken.has(w._leiste_oben_aus) and w._geh == null and not w._geordnet, "zurück beim Lager: alles wieder an seinem Platz")
	h._morning()
	await _warte(0.2)
	h.raetsel._found()
	h.raetsel._done()
	var vorher: Transform3D = m.view_cam.global_transform
	pruef(_knopf(h._card, "Beim Lager bleiben") != null, "«Beim Lager bleiben» ist noch da")
	await _erste_bilder("Spur", func(): h._choose("d1", "follow"), 0)
	_druck("Der Spur folgen (zur Hütte)")
	var ok := await _bis(func(): return h.spiel._geht(), 5.0)
	pruef(ok and str(w.modus) == "spur" and h._card == null, "zu Fuss unterwegs, keine Karte")
	pruef(_knopf(w._leiste, "zu") != null and w._leiste.is_visible_in_tree(), "Leiste mit sichtbarem ×")
	var a: Vector3 = m.explore.person.figur.pos()
	var bp: Vector3 = h._bed_pos()
	pruef(Vector2(a.x - bp.x, a.z - bp.z).length() < 8.0, "beginnt beim Zelt")
	pruef(w._weg_laenge() > 20.0, "Weg zur Hütte: %.0f m" % w._weg_laenge())
	var nass := 0
	for q in w.weg:
		if not w.Welt.wasser(m, q).is_empty() and float(w.Welt.wasser(m, q).get("tiefe", 0.0)) > 0.4:
			nass += 1
	pruef(nass == 0, "der Weg führt nicht durch tiefes Wasser")
	ok = await _bis(func(): return w._hund() != null and w._hund().bereit(), 10.0)
	pruef(ok, "Maggie ist dabei")
	await _bis(func(): return w._weg_s(w._hund().gang.pos) > w._weg_s(m.explore.person.figur.pos()) + 2.5, 8.0)
	pruef(w._weg_s(w._hund().gang.pos) > w._weg_s(m.explore.person.figur.pos()) + 2.5, "Maggie läuft voraus")
	await _warte(2.0)
	pruef(w._weg_s(w._hund().gang.pos) < w._weg_s(m.explore.person.figur.pos()) + 6.5, "… und wartet, wenn man stehen bleibt")
	_kein_tuerfilm("auf der Spur zur Hütte")
	await _nichts_ueberdeckt("Spur")
	await _drehen("Spur", 0)
	await _drehen("Spur, 3 Bilder pro Sekunde", 330)
	w.hinweis()
	pruef(w._punkt_an and w._punkt.layers == 128, "Hinweis: Lichtpunkt nur im Fenster")
	h._set_pause(true)
	await _warte(0.2)
	pruef(_knopf(h._card, "Direkt zur Hütte") != null and _knopf(h._card, "Zurück") != null, "Pause: dieselben Knöpfe (Controller)")
	h._set_pause(false)
	await _warte(0.2)
	pruef(str(w.modus) == "spur" and h._card == null and w._leiste.is_visible_in_tree(), "nach der Pause geht es weiter (keine Karte)")
	await _taste(KEY_ESCAPE)
	ok = await _bis(func(): return str(w.modus) == "" and h._card != null, 3.0)
	pruef(ok and _knopf(h._card, "Beim Lager bleiben") != null and not h.paused, "Esc: zurück zur Wahl")
	await _warte(0.2)
	pruef(m.view_cam.global_transform.origin.distance_to(vorher.origin) < 0.5, "Ansicht wie vorher")
	_druck("Der Spur folgen (zur Hütte)")
	await _bis(func(): return h.spiel._geht(), 5.0)
	_druck("zu", w._leiste)
	await _warte(0.2)
	pruef(str(w.modus) == "" and _knopf(h._card, "Der Spur folgen (zur Hütte)") != null, "×: zurück zur Wahl")
	_druck("Der Spur folgen (zur Hütte)")
	await _bis(func(): return h.spiel._geht(), 5.0)
	var ziele: Array = Array(w.weg)
	ok = await _gehe(ziele, 90.0, func(): return str(w.modus) == "")
	pruef(ok, "den ganzen Weg selbst gegangen")
	pruef(_knopf(h._card, "Zur nächsten Nacht") != null, "an der Hütte: die Karte mit der Seite aus dem Hospizbuch")
	var p0: Vector3 = m.explore.person.figur.pos()
	m.explore.person.test_walk(Vector2(1, 0), 0.6, false)
	await _warte(0.8)
	pruef(m.explore.person.figur.pos().distance_to(p0) < 0.3, "die Karte ist offen: die Figur steht")
	h._set_pause(true)
	h._set_pause(false)
	pruef(_knopf(h._card, "Zur nächsten Nacht") != null, "Pause an der Hütte: dieselbe Karte")
	_druck("Zur nächsten Nacht")
	ok = await _bis(func(): return int(h.chapter) == 2 and str(h.phase) == "intro", 10.0)
	pruef(ok and not h.spiel._geht() and w._knoten.is_empty(), "Nacht 2 beginnt beim Lager")
	pruef(m.view_cam.global_transform.origin.distance_to(vorher.origin) < 0.5, "Ansicht wieder beim Lager")
	pruef(str(h.choices.get("d1", "")) == "follow", "die Wahl ist gemerkt")


class Probe extends Node:
	## sieht am Ende jedes Bilds, was wirklich gezeichnet wird (nach allen Teilen und nach _anordnen)
	var t
	var bilder: Array = []
	var zeiten: Array = []
	var ms := 0

	func _ready() -> void:
		process_priority = 100000

	func _process(_dt: float) -> void:
		if ms > 0:
			OS.delay_msec(ms)                                # langsamer PC
		_sehen.call_deferred()

	func _sehen() -> void:
		bilder.append(t._gezeichnet())
		zeiten.append(Time.get_ticks_msec())


static func _deckt(c: CanvasItem) -> float:
	var a := 1.0
	var n: Node = c
	while n is CanvasItem:
		a *= (n as CanvasItem).modulate.a
		n = n.get_parent()
	return a


func _gezeichnet() -> Dictionary:
	if not h.spiel._geht():
		return {}
	var d := _rechtecke()
	for k in d.keys():
		if _deckt(_teil_von(k)) < 0.05:
			d.erase(k)
	var st: Array = []
	for c in [["grün", m.rover_pad], ["klein", w._geh], ["klein vom Handy", m.handy.geh]]:
		if c[1] != null and is_instance_valid(c[1]) and c[1].is_visible_in_tree() and _deckt(c[1]) >= 0.05:
			st.append(c[0])
	return {"rechtecke": d, "sticks": st}


func _erste_bilder(wo: String, los: Callable, ms: int) -> void:
	"""ab dem ersten sichtbaren Bild nach dem Losgehen: nichts überdeckt, nichts ragt hinaus, genau der richtige Stick"""
	for gr in GROESSEN:
		root.size = gr
		m.explore.person.touch.forced = 1 if gr != Vector2i(1280, 720) else 0
		await _warte(0.5)
		var pr := Probe.new()
		pr.t = self
		pr.ms = ms
		root.add_child(pr)
		await process_frame
		los.call()
		for i in range(45):
			await process_frame
		var e := _auswerten(pr.bilder)
		var erstes: int = e["erstes"]
		var schlecht: Dictionary = e["schlecht"]
		pr.queue_free()
		pruef(erstes > 0 and erstes <= 4, "%s bei %d × %d: sichtbar ab Bild %d" % [wo, gr.x, gr.y, erstes])
		pruef(schlecht.is_empty(), "%s bei %d × %d: ab dem ersten sichtbaren Bild steht alles%s" % [wo, gr.x, gr.y, "" if schlecht.is_empty() else " - (letztes Bild) " + str(schlecht)])
		h.spiel.zu_fuss(false)
		await _warte(0.3)
	m.explore.person.touch.forced = -1
	root.size = Vector2i(1280, 720)
	await _warte(0.3)


func _drehen(wo: String, ms: int) -> void:
	"""nach dem Drehen: in höchstens rund einer Sekunde wieder sichtbar, ab dem ersten sichtbaren Bild richtig. ms = so langsam ist das
	gespielte Gerät je Bild; was der Rechner darüber hinaus braucht (volle CI, 31.12.2026: 100 bis 300 ms je Bild), zählt nicht mit"""
	for gr in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(390, 844), Vector2i(1280, 720)]:
		m.explore.person.touch.forced = 1 if gr != Vector2i(1280, 720) else 0
		var pr := Probe.new()
		pr.t = self
		pr.ms = ms
		root.add_child(pr)
		await process_frame
		var ab: int = pr.bilder.size()
		var t0 := Time.get_ticks_msec()
		root.size = gr
		for i in range(14):
			await process_frame
		var e := _auswerten(pr.bilder.slice(ab))
		var zeit := -1
		if int(e["erstes"]) > 0:
			var vor := t0
			zeit = 0
			for i in range(ab, ab + int(e["erstes"])):
				var dauer: int = int(pr.zeiten[i]) - vor
				zeit += mini(dauer, ms + 33) if ms > 0 else dauer       # (33 ms: ein Bild auf dem Gerät selbst)
				vor = int(pr.zeiten[i])
		pr.queue_free()
		pruef(zeit >= 0 and zeit <= 1300, "%s, gedreht auf %d × %d: sichtbar nach %d Bildern, %d ms" % [wo, gr.x, gr.y, e["erstes"], zeit])
		pruef((e["schlecht"] as Dictionary).is_empty(), "%s, gedreht auf %d × %d: dann steht alles richtig %s" % [wo, gr.x, gr.y, e["schlecht"] if not (e["schlecht"] as Dictionary).is_empty() else ""])


func _auswerten(bilder: Array) -> Dictionary:
	"""{erstes: Nummer des ersten sichtbaren Bilds, schlecht: {was: letztes Bild}}"""
	var s: Vector2 = root.get_visible_rect().size
	var schlecht := {}
	var erstes := -1
	var gehend := 0
	var soll := "klein" if bool(m.handy.on) else "grün"
	for b in bilder:
		if (b as Dictionary).is_empty():
			continue
		gehend += 1
		var d: Dictionary = b["rechtecke"]
		if d.is_empty() and (b["sticks"] as Array).is_empty():
			continue
		if erstes < 0:
			erstes = gehend
		if b["sticks"] != [soll]:
			schlecht["Stick %s statt %s" % [b["sticks"], soll]] = gehend
		var N: Array = d.keys()
		for i in range(N.size()):
			if not Rect2(Vector2.ZERO, s).grow(1.0).encloses(d[N[i]]):
				schlecht["%s ragt hinaus" % N[i]] = gehend
			for j in range(i):
				if (d[N[i]] as Rect2).grow(-1.0).intersects((d[N[j]] as Rect2).grow(-1.0)):
					schlecht["%s / %s" % [N[j], N[i]]] = gehend
	return {"erstes": erstes, "schlecht": schlecht}


func _kein_tuerfilm(wo: String) -> void:
	var n: int = h.filme.gezeigt.size()
	h.filme.zeigen("tuer")
	pruef(not h.filme.laeuft() and h.filme.gezeigt.size() == n, "der Film an der Hüttentür läuft nicht " + wo)


const GROESSEN := [Vector2i(390, 844), Vector2i(844, 390), Vector2i(820, 1180), Vector2i(1280, 720)]


func _rechtecke() -> Dictionary:
	"""was beim Gehen auf dem Bildschirm steht (nur Sichtbares), Name -> Rechteck"""
	var d := {}
	var was := _teile_liste()
	for k in was:
		var c = was[k]
		if c is Control and is_instance_valid(c) and (c as Control).is_visible_in_tree():
			d[k] = (c as Control).get_global_rect()
	return d


func _teil_von(k: String) -> CanvasItem:
	return _teile_liste()[k]


func _teile_liste() -> Dictionary:
	var p = m.explore.person
	var was := {"Leiste der Wege": w._leiste, "Blinki": h.spiel._sag, "Leiste des Hospizes": h.spiel._bar, "Hund-Leiste": p.hund._bar,
			"MoveEye-Bilder": h._hud_bilder, "Titel": h._hud_title, "Untertitel": h._hud_sub, "Alarm": h._hud_alarm, "Esc-Hinweis": h._hud_hint,
			"Kompass": p.sachen._kompass, "Uhr": p.sachen._uhr, "Auge": p.begleiter.auge, "Leiste oben": m.explore, "Menü": p.ruhe.knopf,
			"Camp": p.camp.knopf, "Stick": w._geh if w._geh != null and is_instance_valid(w._geh) and w._geh.is_visible_in_tree() else m.rover_pad}
	for id in p.touch.knoepfe:
		was["Rand " + str(id)] = p.touch.knoepfe[id]
	return was


func _texte_halten(n: int) -> void:
	"""n Bilder (30 = eine Spielsekunde): die Texte oben laufen nach der Uhr ab, der Test rechnet in Bildern. Auf einem vollen Rechner
	dauern 30 Bilder länger als die 9 s des Textes, dann wäre er weg, bevor nachgesehen wird (31.12.2026, dreimal rot)"""
	for i in range(n):
		h.spiel._sag_bis = maxf(h.spiel._sag_bis, h.spiel._now() + 5.0)
		if h._hud.visible:
			var bis: float = Time.get_ticks_msec() / 1000.0 + 5.0
			h._sub_until = maxf(h._sub_until, bis)
			h._alarm_until = maxf(h._alarm_until, bis)
		await process_frame


func _nichts_ueberdeckt(wo: String, leiste := true) -> void:
	"""Handy hoch / quer, iPad, PC: keine zwei Teile übereinander, alle ganz im Bild (Besitzer 25.12.2026)"""
	var p = m.explore.person
	for gr in GROESSEN:
		root.size = gr
		p.touch.forced = 1 if gr != Vector2i(1280, 720) else 0
		h.spiel.sag("Bleib auf den Spuren. Maggie läuft voraus und wartet auf dich, wenn sie dabei ist.", 9.0)
		if h._hud.visible:
			h._sub("Ganz nah, im Nebel: «Hier oben … hier!»", 9.0)
			h._alarm("MoveEye: Alarm – PIR Zelt. Im Kamerabild: niemand.")
		await _texte_halten(30)
		var d := _rechtecke()
		if h._hud.visible and not (d.has("MoveEye-Bilder") and d.has("Untertitel") and d.has("Alarm") and d.has("Camp")):
			pruef(false, "nachts bei %d × %d: Bilder, Untertitel, Alarm und «Camp» sind da" % [gr.x, gr.y])
		var s: Vector2 = root.get_visible_rect().size
		var schlecht: Array = []
		var N: Array = d.keys()
		for i in range(N.size()):
			if not Rect2(Vector2.ZERO, s).grow(1.0).encloses(d[N[i]]):
				schlecht.append("%s ragt hinaus" % N[i])
			for j in range(i):
				if (d[N[i]] as Rect2).grow(-1.0).intersects((d[N[j]] as Rect2).grow(-1.0)):
					schlecht.append("%s / %s" % [N[j], N[i]])
		for k in ["Leiste der Wege", "Blinki", "Hund-Leiste", "Kompass", "Menü", "Stick"]:
			if not d.has(k) and (leiste or k != "Leiste der Wege"):
				schlecht.append("%s fehlt" % k)
		pruef(schlecht.is_empty(), "%s bei %d × %d: nichts überdeckt%s" % [wo, gr.x, gr.y, "" if schlecht.is_empty() else " - " + ", ".join(schlecht)])
		if not schlecht.is_empty() or OS.get_environment("HOSPIZ_RECHT") != "":
			print("   ", d)
	# Handy: mit dem Finger wirklich gehen (der grüne Stick ist dort ausgeblendet)
	root.size = Vector2i(390, 844)
	await _warte(0.6)
	var st: Control = w._stick()
	var p0: Vector3 = p.figur.pos()
	var von: Vector2 = st.get_global_rect().get_center()
	for e in [[true, von], [false, von + Vector2(0, 50)]]:       # nach unten: zurück (vorne kann eine Wand sein)
		var ev: InputEvent = InputEventMouseButton.new() if e[0] else InputEventMouseMotion.new()
		ev.position = e[1]
		ev.global_position = e[1]
		if e[0]:
			ev.button_index = MOUSE_BUTTON_LEFT
			ev.pressed = true
			ev.button_mask = MOUSE_BUTTON_MASK_LEFT
			Input.parse_input_event(ev.duplicate())
		root.push_input(ev)
		await process_frame
	await _warte(1.0)
	pruef(st != m.rover_pad and p.figur.pos().distance_to(p0) > 0.3, "%s, Handy: mit dem Stick gehen (%.1f m)" % [wo, p.figur.pos().distance_to(p0)])
	var los := InputEventMouseButton.new()
	los.button_index = MOUSE_BUTTON_LEFT
	los.position = von
	Input.parse_input_event(los)
	await _warte(0.3)
	p.touch.forced = -1
	root.size = Vector2i(1280, 720)
	await _warte(0.4)
	pruef(m.rover_pad.is_visible_in_tree() and w._geh == null, "%s, PC: wieder der grüne Stick" % wo)


# ---- H4 ------------------------------------------------------------------------------------------------------------------
func _kasten() -> void:
	print("---- H4 der Wandkasten")
	h._night_go()
	h._morning()
	var ok := await _bis(func(): return str(w.modus) == "kasten", 3.0)
	pruef(ok and h._card == null and str(h.raetsel.active) == "k2", "Morgen 2: man steht am Kasten")
	await _warte(0.2)
	pruef(_knopf(w._k_ebene, "zu") != null and _knopf(w._k_ebene, "zu").is_visible_in_tree(), "sichtbares × am Kasten")
	_kein_tuerfilm("am Wandkasten")
	var kp: Vector2 = m.view_cam.unproject_position(w._kasten.global_position)
	pruef(not m.view_cam.is_position_behind(w._kasten.global_position), "der Kasten ist im Bild")
	h.raetsel._part("k2")["code"] = "4071"
	# Tastatur: Ziffern und Pfeile
	await _taste(KEY_4)
	await _taste(KEY_0)
	await _taste(KEY_7)
	pruef(w.code() == "4070" and int(w.wahl) == 3, "Tasten 4 0 7: %s" % w.code())
	await _taste(KEY_DOWN)
	pruef(w.code() == "4079", "Pfeil ab: 9 (%s)" % w.code())
	await _taste(KEY_ENTER)
	await _warte(0.2)
	pruef(str(w.modus) == "kasten" and int(h.raetsel._tries) == 1 and str(w._k_lbl.text).begins_with("Falsch"), "falsch: das Schloss bleibt zu, man bleibt am Kasten")
	# Finger / Maus: jeder Knopf mindestens 46 Punkte, keiner über dem anderen, alle im Bild
	var hm: String = m.handy.mode
	for e in [[Vector2i(1280, 720), hm], [Vector2i(390, 844), hm], [Vector2i(844, 390), hm], [Vector2i(1024, 1366), hm], [Vector2i(820, 1180), hm],
			[Vector2i(390, 844), "tablet"], [Vector2i(844, 390), "tablet"]]:   # («tablet»: Handy-Grösse ohne die runden Knöpfe)
		for blinki in [false, true]:
			var gr: Vector2i = e[0]
			m.handy.mode = e[1]
			root.size = gr
			h.spiel._sag.visible = false
			if blinki:
				h.spiel.sag("Die vier Ziffern stehen warm auf der Aufnahme «Zahlen an der Wand». «Karte mit Hilfe» zeigt sie.", 9.0)
			await _warte(0.25)
			var s: Vector2 = root.get_visible_rect().size
			var ha = m.handy
			var teile := {"Karte oben": w._k_kopf, "Leiste des Hospizes": h.spiel._bar, "Blinki": h.spiel._sag, "Schild «verbunden»": ha.top,
					"Handy-Leiste": ha.bar, "Kreuz": ha.dpad}
			for n in w._k_ebene.find_children("*", "Button", true, false):
				if str(n.name) != "zu":
					teile["Knopf %s %d" % [n.text, teile.size()]] = n
			for id in ha.win_btns:
				teile["Rund " + str(id)] = ha.win_btns[id]
			var d := {}
			for k in teile:
				if teile[k] != null and (teile[k] as Control).is_visible_in_tree() and _deckt(teile[k]) > 0.05:
					d[k] = (teile[k] as Control).get_global_rect()
			var schlecht: Array = []
			var N: Array = d.keys()
			var knoepfe := 0
			for i in range(N.size()):
				if str(N[i]).begins_with("Knopf"):
					knoepfe += 1
					if (d[N[i]] as Rect2).size.x < 44.0 or (d[N[i]] as Rect2).size.y < 44.0:
						schlecht.append("%s zu klein" % N[i])
				if not Rect2(Vector2.ZERO, s).grow(1.0).encloses(d[N[i]]):
					schlecht.append("%s ragt hinaus" % N[i])
				for j in range(i):
					if (d[N[i]] as Rect2).grow(-1.0).intersects((d[N[j]] as Rect2).grow(-1.0)):
						schlecht.append("%s / %s" % [N[j], N[i]])
			if knoepfe != 10 or not d.has("Karte oben") or not d.has("Leiste des Hospizes") or d.has("Blinki") != blinki:
				schlecht.append("es fehlt etwas (%s)" % ", ".join(N))
			if bool(ha.on) and not (d.has("Rund map") or d.size() > 14):
				schlecht.append("die runden Knöpfe des Handys fehlen")
			pruef(schlecht.is_empty(), "Kasten bei %d × %d%s%s: gross genug, im Bild, nichts übereinander%s" % [gr.x, gr.y, " mit Blinki" if blinki else "", "" if e[1] == hm else " ohne runde Knöpfe", "" if schlecht.is_empty() else " - " + ", ".join(schlecht)])
			if not schlecht.is_empty():
				print("   ", d)
			if bool(ha.on):
				pruef(str(w._k_lbl.text).find("▲") >= 0 and str(w._k_lbl.text).find("Enter") < 0, "Handy: der Text für den Finger, nicht für Tasten")
	h.spiel._sag.visible = false
	m.handy.mode = hm
	root.size = Vector2i(1280, 720)
	await _warte(0.25)
	w._k_tasten[3][0].pressed.emit()
	pruef(w.code() == "4070", "▲ am letzten Rad (%s)" % w.code())
	# die Karte als Hilfe und zurück
	_druck("karte", w._k_ebene)
	await _warte(0.1)
	pruef(str(w.modus) == "" and _knopf(h._card, "Hinweis") != null and h.raetsel._entry != null, "Karte mit Hilfe (Hinweis, Eingabefeld)")
	h._set_pause(true)
	h._set_pause(false)
	_druck("Zum Kasten")
	await _warte(0.1)
	pruef(str(w.modus) == "kasten" and w.code() == "4070", "zurück am Kasten, die Räder stehen wie vorher")
	h._set_pause(true)
	await _warte(0.1)
	pruef(not w._k_ebene.visible, "Pause: die Knöpfe am Kasten sind weg")
	h._set_pause(false)
	await _warte(0.1)
	pruef(str(w.modus) == "kasten" and w._k_ebene.visible and h._card == null, "nach der Pause wieder am Kasten")
	# Controller (über padmap.gd wie im Spiel): zuerst falsch -> die Karte mit dem Tipp kommt von selbst
	await _pad(["a"])
	await _warte(0.1)
	pruef(str(w.modus) == "" and int(h.raetsel._tries) >= 2 and h._card != null, "zweimal falsch: die Karte mit dem Tipp kommt von selbst")
	_druck("Zum Kasten")
	await _warte(0.1)
	await _pad(["right"])
	pruef(int(w.wahl) == 0, "Controller ✚ rechts: nächstes Rad (%d)" % int(w.wahl))
	await _pad(["left"])
	pruef(int(w.wahl) == 3, "✚ links: ringsum (%d)" % int(w.wahl))
	await _pad(["up"])
	pruef(w.code() == "4071", "✚ hoch: die Ziffer (%s)" % w.code())
	await _pad(["b"])
	pruef(h._card != null and str(w.modus) == "", "B: die Karte")
	_druck("Zum Kasten")
	await _warte(0.1)
	await _pad(["a"])
	ok = await _bis(func(): return h.raetsel.geloest("k2") and h._card != null, 4.0)
	pruef(ok, "A: richtig - der Kasten geht auf, dann die Karte mit der zweiten Seite")
	pruef(absf(w._deckel.rotation.y) > 1.5, "die Klappe steht offen")
	_druck("Weiter")
	await _warte(0.2)
	pruef(str(h.phase) == "morning" and w._kasten == null and not w._kasten_sicht and h._hut_light.light_energy == 0.0,
			"danach die Morgenkarte, Kasten und Licht weg")


var _pad_an: Array = []


func _pad(tasten: Array) -> void:
	"""ein Druck auf dem Controller am Browser von MoveEye (padmap WEB): echter Weg padmap._process -> _geschichte -> pad()"""
	var ex = m.explore
	for an in [true, false]:
		var b: Array = []
		b.resize(17)
		b.fill(0.0)
		for t in tasten:
			b[int(m.padmap.WB[t])] = 1.0 if an else 0.0
		for i in range(2):
			ex.remote_pad([0.0, 0.0, 0.0, 0.0], b, "Test")
			await process_frame


# ---- H1 ------------------------------------------------------------------------------------------------------------------
func _lichter_an() -> int:
	"""brennende Lichter im / am Hospiz (Raumlichter und Lampen an der Ansicht)"""
	var n := 0
	var mitte: Vector3 = w._haus.origin
	for l in root.find_children("*", "Light3D", true, false):
		if l is DirectionalLight3D or not (l as Light3D).is_visible_in_tree() or (l as Light3D).light_energy <= 0.01:
			continue
		if (l as Light3D).global_position.distance_to(mitte) < 16.0:
			n += 1
	return n


func _kamera_frei() -> bool:
	"""nichts von hospiz_wege.gd hängt mehr an der Kamera der Figur. (In decke_haken darf ein fremder Haken stehen: hoehle_labor.gd
	hängt sich im Bergtal je nach Takt selbst ein und etwas später wieder aus.)"""
	var p = m.explore.person
	return not p.decke_haken.has(w._decke) and w._person == null and not ("xf" in p.par) and (p.regie._decken as Array).is_empty()


func _hospiz(lite: bool) -> void:
	print("---- H1 ins Hospiz", " (Lite)" if lite else "")
	h.filme.gezeigt.clear()
	var lite0 = Engine.get_meta("lite", null)
	if lite:
		Engine.set_meta("lite", true)
		h.command({"do": "start", "chapter": 3, "strength": 0.0})
		await _warte(0.5)
		h.raetsel._part("k3")["solved"] = false
		h.raetsel._save()
		if str(h.raetsel.active) != "k3":
			h.raetsel.evening(3, h._intro_card)
	else:
		h._choose("d2", "back")
	var ok := await _bis(func(): return str(h.raetsel.active) == "k3" and h._card != null, 10.0)
	pruef(ok, "Abend 3: das Schloss am Hospiz (Karte wie bisher)")
	var vorher: Transform3D = m.view_cam.global_transform
	var orte = h._bt.orte
	h.raetsel._try("k3", h.raetsel._solution("k3"))
	await _warte(0.1)
	pruef(_knopf(h._card, "Hineingehen") != null and _knopf(h._card, "Draussen bleiben") != null, "offen: hineingehen oder draussen bleiben")
	if not lite:
		await _erste_bilder("Hospiz", func(): w.hospiz_start(), 0)
		_druck("Draussen bleiben")
		pruef(_knopf(h._card, "Weiter") != null, "draussen bleiben: die Karte wie bisher")
		w.hospiz_karte()
	_druck("Hineingehen")
	ok = await _bis(func(): return h.spiel._geht(), 5.0)
	pruef(not h.filme.laeuft() and not "morgen" in h.filme.gezeigt, "kein Film, solange man im Hospiz ist")
	pruef(ok and str(w.modus) == "hospiz" and w.raum() == "halle", "zu Fuss in der Halle, hinter der Haustür")
	pruef(w._leiste != null and _knopf(w._leiste, "zu") != null, "Leiste mit sichtbarem ×")
	pruef("halle" in w.info()["licht"] and not "gaststube" in w.info()["licht"], "zuerst brennt das Licht in der Halle")
	if not lite:
		await _warte(0.4)
		await _taste(KEY_ESCAPE)
		ok = await _bis(func(): return str(w.modus) == "" and _knopf(h._card, "Hineingehen") != null, 3.0)
		pruef(ok and _kamera_frei() and m.view_cam.global_transform.origin.distance_to(vorher.origin) < 0.5,
				"Esc: wieder die Karte, Kamera und Ansicht wie vorher")
		print("   Esc: Karte %s · Pause %s · decke_haken %s · Ansicht %.2f m daneben (%s -> %s) · zu Fuss %s" % [ok, h.paused, m.explore.person.decke_haken,
				m.view_cam.global_transform.origin.distance_to(vorher.origin), vorher.origin, m.view_cam.global_transform.origin, h.spiel._geht()])
		_druck("Hineingehen")
		await _bis(func(): return h.spiel._geht(), 5.0)
	await _warte(2.6)
	var W := func(x: float, z: float) -> Vector3: return w._haus * Vector3(x, 0, z)
	var st := {"n": 0, "wand": 0, "decke": 0, "kopf": 0, "licht": 0, "sprung": 0.0, "min": 99.0, "aus": 0}
	var alt := {"p": m.view_cam.global_position, "f": m.explore.person.figur.pos()}
	var kamera := func():
		var c: Vector3 = w._haus.affine_inverse() * m.view_cam.global_position
		var kopf: Vector3 = m.explore.person.figur.pos() + Vector3(0, 1.45, 0)
		var r: String = w.raum()
		st["n"] += 1
		st["licht"] = maxi(st["licht"], _lichter_an())
		var d: float = m.view_cam.global_position.distance_to(kopf)
		st["min"] = minf(st["min"], d)
		if d < 0.6:
			st["kopf"] += 1
		var df: float = (m.explore.person.figur.pos() as Vector3).distance_to(alt["f"])
		var sp: float = m.view_cam.global_position.distance_to(alt["p"]) - df
		if sp > 0.4:
			print("   Sprung %.2f m: Figur %s -> %s, Kamera %s -> %s" % [sp, w._haus.affine_inverse() * alt["f"], w._haus.affine_inverse() * m.explore.person.figur.pos(), w._haus.affine_inverse() * alt["p"], c])
		st["sprung"] = maxf(st["sprung"], sp)
		alt["p"] = m.view_cam.global_position
		alt["f"] = m.explore.person.figur.pos()
		if absf(c.x) < 10.0 and absf(c.z) < 6.0 and c.y > 2.17 and r != "":
			st["decke"] += 1
		for o in m._ob_near(Vector2(m.view_cam.global_position.x, m.view_cam.global_position.z)):
			if float(m._ob_closest(o, Vector2(m.view_cam.global_position.x, m.view_cam.global_position.z))[1]) < 0.02 \
					and m.view_cam.global_position.y - m.ground_y(m.view_cam.global_position.x, m.view_cam.global_position.z) < float(o.get("ht", 3.0)):
				st["wand"] += 1
				break
	alt["p"] = m.view_cam.global_position
	alt["f"] = m.explore.person.figur.pos()
	for o in m._ob_near(Vector2(W.call(0.0, 5.65).x, W.call(0.0, 5.65).z)):      # nur ein Hinweis (bergtal_orte.gd _wall)
		var ab: float = m._ob_closest(o, Vector2(W.call(0.0, 5.65).x, W.call(0.0, 5.65).z))[1]
		if ab < 0.0:
			print("   Haustür zugemauert: Wandstück %.2f x %.2f m, %.1f m hoch" % [2.0 * o["h"].x, 2.0 * o["h"].y, float(o.get("ht", 0.0))])
	if not lite:
		await _nichts_ueberdeckt("Hospiz")
		w._hinstellen(w.START, Vector3(0, 0, -1))             # (der Stick-Test ging rückwärts an die Haustür)
		await _warte(0.5)
		alt["p"] = m.view_cam.global_position
		alt["f"] = m.explore.person.figur.pos()
	pruef("gaststube" in w.info()["licht"] and int(w.stufe) == 1, "nach einem Moment geht das Licht der Gaststube an")
	# die Wände halten: gegen die Wand zwischen Halle und Gaststube, neben der Tür
	if not lite:
		await _gehe([W.call(0.0, 0.5), W.call(-5.0, 0.5)], 10.0, func(): return w.raum() != "halle", kamera)
		pruef(w.raum() == "halle", "durch die Wand geht es nicht")
	ok = await _gehe([W.call(0.0, 2.7), W.call(-0.9, 2.55), W.call(-2.6, 2.65)], 30.0, func(): return w.raum() == "gaststube", kamera)
	pruef(ok, "in die Gaststube")
	ok = await _gehe([W.call(-3.0, 2.5), W.call(-8.6, 2.45)], 40.0, func(): return str(w.modus) == "haken", kamera)
	pruef(ok, "durch die Gaststube bis zum leeren Haken")
	await _warte(0.1)
	pruef(m.explore.person.leisten_haken.has(w._leiste_oben_aus), "am Haken bleibt die Anordnung, bis man weitergeht")
	print("   Kamera: ", st, " · Figur ", w._haus.affine_inverse() * m.explore.person.figur.pos() if h.spiel._geht() else "-")
	pruef(st["wand"] == 0, "Kamera nie in einer Wand (%d Bilder)" % st["n"])
	pruef(st["decke"] == 0, "Kamera nie über der Decke (und unter der weissen Fläche auf 2.2 m)")
	pruef(st["kopf"] <= int(st["n"] * 0.02), "Kamera nicht im Kopf (%d, nächste %.2f m)" % [st["kopf"], st["min"]])
	pruef(st["sprung"] < 0.6, "Kamera springt nicht (%.2f m in einem Bild)" % st["sprung"])
	pruef(st["licht"] <= (1 if lite else 3), "Lichter: höchstens %d" % st["licht"])
	var frei: bool = h._card == null
	ok = await _bis(func(): return h._card != null, 4.0)
	pruef(frei and ok and _knopf(h._card, "Weiter") != null, "zuerst sieht man den Haken, dann kommt die Karte «Der leere Haken»")
	_druck("Weiter")
	await _warte(0.3)
	pruef(str(h.phase) == "intro" and str(w.modus) == "" and not h.spiel._geht(), "weiter: die Einleitung der dritten Nacht")
	pruef(m.view_cam.global_transform.origin.distance_to(vorher.origin) < 0.5, "Ansicht wieder beim Lager")
	pruef(_kamera_frei() and not m.explore.person.halte_haken.has(w._steht) and (m.explore.person.regie._decken as Array).is_empty(),
			"Raum-Kamera ausgehängt")
	await _warte(2.8)
	var tuer: bool = absf(rad_to_deg(orte.hospiz["doors"]["eingang"].rotation.y) - 78.0) < 1.0 and absf(rad_to_deg(orte.hospiz["doors"]["gaststube"].rotation.y) + 70.0) < 1.0
	pruef(tuer, "Türen wie ab Werk")
	pruef(orte.hospiz["lights"].values().all(func(l): return not l.visible), "Lichter im Hospiz wieder aus")
	if not lite:
		h._night_go()
		h._morning()
		pruef(h.filme.laeuft() and str(h.filme.name_) == "morgen" and str(w.modus) == "" and h._card == null, "nach der dritten Nacht: der Film «Morgen am Pass»")
		await _warte(0.5)
		h.filme.ueberspringen()
		pruef(str(h.phase) == "ending" and h._card != null, "danach die Schlusskarte")
		h.stop()
		h.command({"do": "start", "chapter": 3, "strength": 0.0})
		await _warte(1.0)
		# mittendrin beenden: alles weg
		w.hospiz_karte()
		_druck("Hineingehen")
		await _bis(func(): return h.spiel._geht(), 5.0)
		h._set_pause(true)
		await _warte(0.1)
		pruef(_knopf(h._card, "Direkt zum Haken") != null, "Pause im Hospiz: «Direkt zum Haken» auch für den Controller")
		_druck("Direkt zum Haken")
		ok = await _bis(func(): return str(w.modus) == "haken" or w.raum() == "gaststube", 3.0)
		pruef(ok, "«Direkt zum Haken»: man steht in der Gaststube")
		h.stop()
		await _warte(0.3)
		pruef(str(w.modus) == "" and not m.explore.on and orte.hospiz["lights"].values().all(func(l): return not l.visible), "Beenden im Hospiz räumt alles auf")
	else:
		h.stop()
		if lite0 == null:
			Engine.remove_meta("lite")
		else:
			Engine.set_meta("lite", lite0)


func _ende() -> void:
	if h != null and h.running:
		h.stop()
	DirAccess.remove_absolute(OS.get_user_data_dir().path_join("bergtal_horror.json"))
	if errs.is_empty():
		print("Hospiz-Wege-Test OK")
		quit(0)
	else:
		push_error("Hospiz-Wege-Test: " + " · ".join(errs))
		quit(1)
