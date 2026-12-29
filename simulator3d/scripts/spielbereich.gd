extends Node
## Spielbereich (Besitzer 31.10.2026, Paket «Spielbereich»): ein eigener Startbildschirm «Spielen» – wie der Reiter «Spielen»
## von MoveEye (Teil 639i, gleicher Aufbau). Geschichten-Menü (Besitzer 31.10.2026): Kopfzeile (Stufe, Spielstand, «Spielstand
## wechseln»), ganz oben «Weiterspielen: <Geschichte>, <Kapitel/Region> (x %)», dann zwei Bereiche:
##   * «Geschichten» = Storys mit Kapiteln als grosse Karten (geschichten.gd: Regal, gemeinsamer Start, Bilder).
##   * «Entdecken» = die Orte der Reihe nach (früher «Abenteuer»): Camping-Platz → Ferienpark → Bergtal → Zuhause.
##   Die Abzeichen stehen im Entdeckungsbuch (entdecken.gd ruft badge_grid() auf), nicht mehr auf dieser Seite.
##   * Blinki oben als Begleiter: begrüsst beim ersten Mal, gibt einen Tipp (das Nächste, das jetzt zu finden ist), freut sich
##     über eine neue Stufe oder ein geschafftes Abenteuer. Keine Musik, keine besonderen Animationen (nur Blinkis Blinzeln).
##   * Entdecken (früher «Abenteuer») = die Szenen als Kapitel, eins nach dem anderen: Camping-Platz → Ferienpark → Bergtal → Zuhause. Ein Kapitel
##     ist offen, wenn das vorherige zur Hälfte entdeckt ist (oder man schon dort war); «Neu» = offen, noch nie besucht.
##     Fortschritt pro Kapitel: «12 von 34 entdeckt» aus main.entdecken (zählt, was dort schon angemeldet wurde).
##   * Abzeichen-Sammlung: die Spiel-Abzeichen (game.gd BADGES, alle Namen dieses PCs zusammen) und je ein Kapitel-Abzeichen.
##   * Stufe des Spielers (pro Spielstand, A6: user://spiel/spielbereich.json = Platz 1, sonst user://spielstand/<n>/):
##     steigt mit Entdeckungen, Abzeichen, geschafften Abenteuern und der Erfahrung aus dem Bergtal-Abenteuer (ein Level
##     für alles, spielstand.gd). Keine Rangliste.
##   * «🥾 Frei erkunden» (Besitzer 21.11.2026) unter den Geschichten: Erkunden gleich mit der eigenen Figur, in der Welt, die
##     gerade geladen ist (explore.gd frei_erkunden, explore_person.gd). /control {"action": "spielbereich", "do": "frei"}.
##   * Knöpfe: «Abenteuer starten» (Szene wechseln – Haken adventure_hooks[id] für das spätere Bergtal-Abenteuer),
##     «Spiel-Assistent» (gamewiz.gd), «Entdeckungsbuch» (entdecken.gd).
## /control {"action": "spielbereich", "do": "info" | "open" | "close" | "start" (id) | "seen" | "reset"} – MoveEye zeigt info().

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const Tour = preload("res://scripts/tour.gd")

const SAVE := "user://spiel/spielbereich.json"
# [scene id, chapter name, short text, chapter badge symbol, chapter badge name]
const CHAPTERS := [["camping", "Camping-Platz", "Der erste Abend: Zelt, Feuerstelle und neugierige Tiere.", "⛺", "Camper"],
		["ferienpark", "Ferienpark", "Ein grosser Platz am See – viele Leute, viel zu entdecken.", "🏖", "Feriengast"],
		["bergtal", "Bergtal", "Alp, See und Pass – einsam und wild.", "⛰", "Bergfuchs"],
		["daheim", "Zuhause", "Haus, Garten und Baustelle – zu Hause aufpassen.", "🏠", "Heimwächter"]]
# experience points of the level (own curve, gentler than gamexp.gd: 2 = 100, 3 = 300, 4 = 600, 5 = 1000 …)
const XP_DISC := 10                        # per discovery
const XP_BADGE := 25                       # per different badge (game or chapter)
const XP_DONE := 100                       # per finished adventure
const XP_VISIT := 20                       # per adventure started
const MAX_LV := 30

var main
var adventure_hooks := {}                  # id -> Callable: «Abenteuer starten» of a chapter (later: bergtal.gd); none = set_scene
var data := {"visited": [], "seen_lv": 1, "greeted": false, "done_seen": []}
var save_path := SAVE                      # Entwicklertool 3 (devtool_kapitel.gd): the test state goes to its own file (only until restart)
var _body: VBoxContainer = null
var _t := 0.0
var _gross := false                        # Nr. sim-62: beim Gamen ganzes Bild (gamen.gd), sonst das Fenster wie immer
var _gross_vs := Vector2.ZERO
var regal                                  # geschichten.gd: the shelf «Geschichten» and the common start of the stories


static func need(lv: int) -> int:
	return 50 * (lv - 1) * lv


static func level_of(xp: int) -> int:
	var lv := 1
	while lv < MAX_LV and xp >= need(lv + 1):
		lv += 1
	return lv


func _ready() -> void:
	save_path = preload("res://scripts/spielstand.gd").path_sb()   # A6: the file of the active Spielstand (place 1 = SAVE)
	_load()
	regal = preload("res://scripts/geschichten.gd").new()          # Geschichten-Menü
	regal.main = main
	regal.sb = self
	regal.name = "Geschichten"
	add_child(regal)


func _load() -> void:
	if not FileAccess.file_exists(save_path):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(save_path))
	if typeof(d) == TYPE_DICTIONARY:
		for k in data:
			if d.has(k) and typeof(d[k]) == typeof(data[k]):
				data[k] = d[k]
		data["seen_lv"] = int(d.get("seen_lv", 1))


func save() -> void:
	DirAccess.make_dir_recursive_absolute(save_path.get_base_dir())
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(data))
		f.close()


func _process(dt: float) -> void:
	if _gross and is_open() and get_viewport().get_visible_rect().size != _gross_vs:
		_paint()                                         # Nr. sim-62: beim Gamen füllt die Seite das Bild (gedreht, Fenster kleiner)
	_t -= dt
	if _t > 0.0 or main == null:
		return
	_t = 1.0
	var sc: String = main.scene
	if _chapter_of(sc) >= 0 and not (sc in data["visited"]):        # a chapter counts as started when its scene ran once
		data["visited"].append(sc)
		save()


# ---- the state -----------------------------------------------------------------------------------------------------------
func _chapter_of(id: String) -> int:
	for i in range(CHAPTERS.size()):
		if CHAPTERS[i][0] == id:
			return i
	return -1


func _exists(id: String) -> bool:
	for s in main.Scenes.LIST:
		if s[0] == id:
			return true
	return false


func tile_text() -> String:
	"""the small line of the quick tile «Spielen»"""
	return T.t("Stufe %d", [int(level().lv)])


var _gb_cache := {}
var _gb_t := -100.0


func _game_badges() -> Dictionary:
	"""badge -> how often, all (human) names of this PC together (the file is read at most every 5 s)"""
	if main.game == null:
		return {}
	if main.now() - _gb_t < 5.0:
		return _gb_cache
	_gb_t = main.now()
	var out := {}
	_gb_cache = out
	var all: Dictionary = main.game.badges_all()
	for nm in all:
		if str(nm).begins_with("bot ") or typeof(all[nm]) != TYPE_DICTIONARY:
			continue
		for b in all[nm]:
			out[b] = int(out.get(b, 0)) + int(all[nm][b])
	return out


func chapters() -> Array:
	"""[{id, n, name, short, found, total, visited, exists, state, current, badge}] - state: locked | new | open | done | soon"""
	var out := []
	var prev_ok := true
	for i in range(CHAPTERS.size()):
		var c: Array = CHAPTERS[i]
		var id: String = c[0]
		var ex := _exists(id)
		var f: int = main.entdecken.count(id) if main.entdecken != null else 0
		var n: int = main.entdecken.total(id) if main.entdecken != null else 0
		var vis: bool = id in data["visited"] or n > 0
		var done: bool = vis and (f >= n if n > 0 else true) and n > 0
		var st := "locked"
		if not ex:
			st = "soon"
		elif done:
			st = "done"
		elif prev_ok or vis:
			st = "open" if vis else "new"
		out.append({"id": id, "n": i + 1, "name": T.t(c[1]), "short": T.t(c[2]), "found": f, "total": n, "visited": vis, "exists": ex,
				"state": st, "current": main.scene == id, "badge": c[3], "badge_name": T.t(c[4])})
		# the next chapter opens when this one is half discovered (or has nothing to discover and was visited);
		# a chapter that is not there yet (Bergtal before its release) does not block the ones after it
		prev_ok = (not ex and prev_ok) or done or (vis and (n == 0 or f * 2 >= n))
	return out


func badges() -> Array:
	"""[{id, sym, name, n, kind}] - the game badges (game.gd) and one per adventure"""
	var out := []
	var gb := _game_badges()
	if main.game != null:
		for b in main.game.BADGES:
			out.append({"id": b, "sym": str(main.game.BADGES[b][0]), "name": T.t(str(main.game.BADGES[b][1])), "n": int(gb.get(b, 0)), "kind": "game"})
	for c in chapters():
		out.append({"id": "ch_" + str(c.id), "sym": c.badge, "name": c.badge_name, "n": 1 if c.state == "done" else 0, "kind": "chapter"})
	out.append_array(preload("res://scripts/geschichten_faden.gd").abzeichen(main))   # Roter Faden: beide Geschichten
	var Ei = preload("res://scripts/bergtal_ei.gd")         # a secret badge: only there (and shown) once it is found
	if main.entdecken != null and main.entdecken.is_found(Ei.ID):
		out.append({"id": Ei.BADGE, "sym": "🥚", "name": T.t("Murmeltier-Geheimnis"), "n": 1, "kind": "secret"})
	return out


func level() -> Dictionary:
	var ch := chapters()
	var disc := 0
	var done := 0
	var vis := 0
	for c in ch:
		disc += int(c.found)
		done += 1 if c.state == "done" else 0
		vis += 1 if c.visited else 0
	var nb := 0
	for b in badges():
		nb += 1 if int(b.n) > 0 else 0
	# A6 «Ein Level für alles» (Besitzer 31.10.2026): the experience of the Bergtal adventure counts too (same Spielstand)
	var ab_xp: int = int(main.abenteuer.P.get("xp", 0)) if main != null and main.abenteuer != null else 0
	var xp := disc * XP_DISC + nb * XP_BADGE + done * XP_DONE + vis * XP_VISIT + ab_xp
	var lv := level_of(xp)
	return {"lv": lv, "xp": xp, "from": need(lv), "to": need(lv + 1), "disc": disc, "badges": nb, "done": done, "ab_xp": ab_xp,
			"parts": [["Entdeckungen", disc * XP_DISC], ["Abzeichen", nb * XP_BADGE], ["Orte ganz entdeckt", done * XP_DONE], ["Orte besucht", vis * XP_VISIT],
				["Die Karte des Grossvaters", ab_xp]]}


func blinki(mark := false) -> Dictionary:
	"""what Blinki says now: {mood: normal | point | happy, title, text}. mark = remember it (the screen was shown)"""
	var lv := level()
	var ch := chapters()
	var r := {}
	var fresh_done := ""
	for c in ch:
		if c.state == "done" and not (c.id in data["done_seen"]):
			fresh_done = c.name
			if mark:
				data["done_seen"].append(c.id)
	if int(lv.lv) > int(data["seen_lv"]):
		r = {"mood": "happy", "title": T.t("Juhu, Stufe %d!", [int(lv.lv)]), "text": T.t("Du hast %d Erfahrungspunkte gesammelt. Weiter so!", [int(lv.xp)])}
	elif fresh_done != "":
		r = {"mood": "happy", "title": T.t("Geschafft: %s!", [fresh_done]), "text": T.t("Alles entdeckt – der nächste Ort wartet schon.")}
	elif not bool(data["greeted"]):
		r = {"mood": "normal", "title": T.t("Hallo, ich bin Blinki!"),
				"text": T.t("Hier spielst du Geschichten und entdeckst die Orte der Reihe nach. Entdecke alles, sammle Abzeichen – so steigt deine Stufe.")}
	else:
		r = {"mood": "point", "title": T.t("Schön, bist du wieder da!"), "text": _tip(ch)}
	if mark:
		data["seen_lv"] = maxi(int(data["seen_lv"]), int(lv.lv))
		data["greeted"] = true
		save()
	return r


func _tip(ch: Array) -> String:
	for c in ch:
		if c.current and c.state != "done":
			var id: String = main.entdecken.nearest_possible() if main.entdecken != null else ""
			if id != "":
				return main.entdecken.hint_text(id)
			if int(c.total) > int(c.found):
				return T.t("«%s»: noch %d zu entdecken – manches gibt es nur nachts, bei Regen oder am Morgen.", [c.name, int(c.total) - int(c.found)])
	for c in ch:
		if c.state == "new":
			return T.t("Neu: «%s» wartet auf dich!", [c.name])
	for c in ch:
		if c.state == "open":
			return T.t("Weiter geht es mit dem Entdecken: «%s».", [c.name])
	return T.t("Spiel eine Runde mit Freunden – jedes neue Abzeichen gibt Punkte.")


func info() -> Dictionary:
	var ch := chapters()
	var cur := ""
	for c in ch:
		if c.current:
			cur = c.id
	var SS = preload("res://scripts/spielstand.gd")
	return {"ok": true, "chapters": ch, "badges": badges(), "level": level(), "blinki": blinki(false), "current": cur,
			"open": is_open(), "scene": main.scene, "stories": regal.stories() if regal != null else [],
			"resume": regal.resume_info() if regal != null else {}, "slot": {"n": SS.slot(), "name": SS.name_of(SS.slot())},
			"kids": bool(main.get("kids_on")), "playing": playing()}


func playing() -> String:
	"""3.51.x: the story that runs now with a figure that walks («maggie») or «horror», else "" - MoveEye names its touch
	stick «gehen» then instead of «fliegen» (470 simTouchPad)"""
	if main.get("maggie") != null and bool(main.maggie.get("running")):
		return "maggie"
	if main.get("horror") != null and bool(main.horror.get("running")):
		return "horror"
	return ""


# ---- actions -------------------------------------------------------------------------------------------------------------
func start_adventure(id: String) -> Dictionary:
	"""«Hinreisen» (section «Entdecken»): the hook of the chapter (later the Bergtal adventure), otherwise into its scene"""
	var c := {}
	for x in chapters():
		if x.id == id:
			c = x
	if c.is_empty():
		return {"ok": false, "error": "unknown chapter"}
	if c.state in ["locked", "soon"]:
		return {"ok": false, "error": c.state}
	preload("res://scripts/klang.gd").erleben(id)      # Spielton: this place is a game now (music, sounds) until the next scene
	if adventure_hooks.has(id) and (adventure_hooks[id] as Callable).is_valid():
		(adventure_hooks[id] as Callable).call()
	elif main.scene != id and not main.platz_laden(id):
		return {"ok": false, "error": "scene"}
	if not (id in data["visited"]):
		data["visited"].append(id)
		save()
	close()
	preload("res://scripts/spieltest.gd").ereignis("spielbereich", "start", {"einheit": str(CHAPTERS[int(c.n) - 1][1]), "szene": id, "id": id})   # Spieltest-Assistent
	if main.mehr != null:
		main.mehr.toast(T.t("«%s» – viel Spass beim Entdecken!", [str(c.name)]))
	if main.gamen != null and main.gamen.an():             # Nr. sim-62: beim Gamen ist man dort gleich als Figur unterwegs (ohne
		main.explore.hell_beginnen()                       # Bedienfeld gäbe es sonst keinen Ausweg aus der leeren Ansicht)
	return {"ok": true, "id": id}


func reset() -> void:
	data = {"visited": [], "seen_lv": 1, "greeted": false, "done_seen": []}
	save()


func is_open() -> bool:
	return main.mehr != null and main.mehr.win_id == "spiel" and _body != null and is_instance_valid(_body)


func close() -> void:
	if is_open() or (main.mehr != null and main.mehr.win_id == "gstart"):
		main.mehr.close_window()


func toggle() -> void:
	if is_open():
		close()
	else:
		open()


# ---- the start screen «Spielen» (a window of «Mehr», like the Entdeckungsbuch) ------------------------------------------
func open() -> void:
	if main.mehr == null:
		return
	main.mehr.close_menu()
	_body = main.mehr._window(T.t("Spielen"), "pad")
	main.mehr.win_id = "spiel"
	_gross = preload("res://scripts/gamen.gd").weg(main)
	if _gross:
		main.mehr.win.set_meta("voll", true)
		main.mehr.win.set_meta("waechter_aus", true)     # (rechnet seine Grösse selbst; ✕ und «Schliessen» sind da)
		main.mehr.win.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var x: Button = main.mehr.win.find_child("schliessen", true, false)
		x.custom_minimum_size = Vector2(44, 44)
		(x.get_child(0) as Control).position = Vector2(14, 14)
		(x.get_parent().get_child(0) as Control).size_flags_vertical = Control.SIZE_SHRINK_CENTER   # (Symbol und Titel auf einer Höhe)
	_paint()


func _voll(W: float) -> void:
	"""das Fenster als ganzes Bild: deckend, der Inhalt W breit in der Mitte"""
	_gross_vs = get_viewport().get_visible_rect().size
	var st := UI.box(UI.ka("bg") if UI.kacheln else UI.BG, UI.LINE, 0, 14, 0)
	st.bg_color.a = 1.0                                    # («Liste» macht Flächen durchsichtig)
	st.content_margin_left = maxf(14.0, floorf((_gross_vs.x - W - 14.0) * 0.5))
	st.content_margin_right = maxf(6.0, st.content_margin_left - 14.0)
	main.mehr.win.add_theme_stylebox_override("panel", st)
	_body.size_flags_vertical = Control.SIZE_EXPAND_FILL


func _paint() -> void:
	if _body == null or not is_instance_valid(_body):
		return
	for c in _body.get_children():
		if _gross:
			_body.remove_child(c)                            # (sonst zählt das Alte beim Drehen noch ein Bild lang mit)
		c.queue_free()
	var vw: float = get_viewport().get_visible_rect().size.x
	var schmal := vw < 540.0                               # a phone held upright (22.12.2026): one column in the full width - the
	var W := 620.0 if not schmal else vw - 56.0           # window was made half as big to fit (buttons 20 points high)
	if _gross:
		W = clampf(vw - 60.0, 260.0, 940.0)
		_voll(W)
	var kid := bool(main.get("kids_on"))
	var fz := 1.25 if kid else 1.0
	var vh: float = get_viewport().get_visible_rect().size.y
	var SS = preload("res://scripts/spielstand.gd")
	# the head line: level, Spielstand, «Spielstand wechseln»
	var lv := level()
	var lh: Container = HFlowContainer.new() if schmal else HBoxContainer.new()
	lh.add_theme_constant_override("h_separation" if schmal else "separation", 10)
	_body.add_child(lh)
	var ll := Label.new()
	ll.text = T.t("⭐ Stufe %d", [int(lv.lv)])
	ll.add_theme_font_override("font", UI.heading_font())
	ll.add_theme_font_size_override("font_size", int(16 * fz))
	lh.add_child(ll)
	var lx := UI.small(T.t("%d Punkte · noch %d bis Stufe %d", [int(lv.xp), int(lv.to) - int(lv.xp), int(lv.lv) + 1]))
	lx.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if schmal:
		lx.custom_minimum_size.x = W - 110.0
	lx.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	lx.tooltip_text = T.t("Entdeckung +%d · Abzeichen +%d · Ort ganz entdeckt +%d · Ort besucht +%d", [XP_DISC, XP_BADGE, XP_DONE, XP_VISIT]) \
			+ "\n" + T.t("Dazu die Erfahrung aus «Die Karte des Grossvaters» (%d) – eine Stufe für alles, pro Spielstand.", [int(lv.ab_xp)])
	lx.mouse_filter = Control.MOUSE_FILTER_PASS
	lh.add_child(lx)
	var sn := UI.small(T.t("Spielstand: %s", [SS.name_of(SS.slot()) if SS.name_of(SS.slot()) != "" else str(SS.slot())]), UI.TXT)
	sn.autowrap_mode = TextServer.AUTOWRAP_OFF
	sn.add_theme_font_size_override("font_size", int(13 * fz))
	sn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	lh.add_child(sn)
	var sw := Button.new()
	sw.text = T.t("Spielstand wechseln")
	sw.add_theme_font_size_override("font_size", int(13 * fz))
	sw.pressed.connect(func(): regal.open_slots())
	lh.add_child(sw)
	var lb := ProgressBar.new()
	lb.show_percentage = false
	lb.custom_minimum_size = Vector2(W, 6)
	lb.min_value = float(lv.from)
	lb.max_value = float(lv.to)
	lb.value = float(lv.xp)
	_body.add_child(lb)
	# «Weiterspielen: <Geschichte>, <Kapitel/Region> (x %)» - the story played last
	var rs: Dictionary = regal.resume_info()
	if not rs.is_empty():
		var rb := Button.new()
		rb.text = "▶  " + str(rs["text"])
		rb.custom_minimum_size = Vector2(W, 46 if not kid else 54)
		if schmal:
			rb.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		rb.add_theme_font_size_override("font_size", int(15 * fz))
		UI.primary(rb)
		var rid: String = rs["id"]
		rb.pressed.connect(func(): regal.weiter(rid))
		_body.add_child(rb)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.custom_minimum_size = Vector2(W + 14.0, clampf(vh - 300.0 - (50.0 if not rs.is_empty() else 0.0), 220.0, 720.0))
	if _gross:
		sc.custom_minimum_size.y = 120.0
		sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_body.add_child(sc)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 8)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(list)
	# the stories (geschichten.gd)
	list.add_child(_head(T.t("Geschichten"), fz))
	list.add_child(regal.shelf(W))
	list.add_child(_frei_knopf(W, fz))                    # 21.11.2026: «🥾 Frei erkunden» - the own figure, every world
	for e in _frei_weiter():                              # Etappe 4: the remembered place, start points of other games
		var wb := Button.new()
		wb.text = "▶  " + str(e[1])
		wb.alignment = HORIZONTAL_ALIGNMENT_LEFT
		wb.custom_minimum_size = Vector2(W, 40 if fz <= 1.0 else 48)
		wb.add_theme_font_size_override("font_size", int(13 * fz))
		var wid: String = str(e[0])
		wb.pressed.connect(func(): close(); main.explore.hell_beginnen(wid))
		list.add_child(wb)
	# discovering: the places one after the other, with Blinki's tip
	list.add_child(_head(T.t("Entdecken"), fz))
	var bk: Dictionary = blinki(true)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	list.add_child(row)
	var fig = Tour.BlinkiView.new()
	fig.mood = str(bk.mood)
	fig.custom_minimum_size = Vector2(40, 46)
	fig.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(fig)
	var say := PanelContainer.new()
	say.add_theme_stylebox_override("panel", UI.box(UI.FIELD, UI.LINE, 14, 8, 1))
	say.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(say)
	var sv := VBoxContainer.new()
	sv.add_theme_constant_override("separation", 2)
	say.add_child(sv)
	var st := Label.new()
	st.text = str(bk.title)
	st.add_theme_font_override("font", UI.heading_font())
	st.add_theme_font_size_override("font_size", int(14 * fz))
	sv.add_child(st)
	var sx := UI.small(str(bk.text), UI.TXT)
	sx.add_theme_font_size_override("font_size", int(12 * fz))
	sx.custom_minimum_size = Vector2(W - 90.0, 0)
	sv.add_child(sx)
	for c in chapters():
		list.add_child(_chapter_row(c, W))
	# the buttons
	var bt: Container = HFlowContainer.new() if schmal else HBoxContainer.new()
	if schmal:
		bt.add_theme_constant_override("h_separation", 8)
		bt.add_theme_constant_override("v_separation", 8)
		if not _gross:
			_hoehe_einpassen(sc)
	else:
		bt.add_theme_constant_override("separation", 8)
		(bt as HBoxContainer).alignment = BoxContainer.ALIGNMENT_END
	_body.add_child(bt)
	var gw := Button.new()
	gw.text = T.t("Spiel-Assistent")
	gw.tooltip_text = T.t("Team gegen MoveEye: Mitspieler mit dem Handy")
	gw.pressed.connect(func():
		close()
		if main.gamewiz != null:
			main.gamewiz.open_wiz())
	bt.add_child(gw)
	var bb := Button.new()
	bb.text = T.t("Entdeckungsbuch")
	bb.tooltip_text = T.t("Alles Entdeckte und die Abzeichen")
	bb.pressed.connect(func():
		if main.entdecken != null:
			main.entdecken.open_book())
	bt.add_child(bb)
	var cl := Button.new()
	cl.text = T.t("Schliessen")
	cl.pressed.connect(func(): if not main.gamen.zurueck(): close())   # Nr. sim-62: beim Gamen zum Startbild
	bt.add_child(cl)
	if UI.kacheln:
		preload("res://scripts/kacheln.gd").masse(_body)     # (before the height of the list is worked out)


func _hoehe_einpassen(sc: ScrollContainer) -> void:
	"""a phone held upright: the list is as high as the free room allows (else fenster_waechter.gd makes the window smaller)"""
	for i in range(2):
		await get_tree().process_frame                   # (the wrapped lines know their height only after a frame)
		if not is_instance_valid(sc) or main.mehr == null or main.mehr.win == null or not is_instance_valid(main.mehr.win):
			return
		var h = main.get("handy")
		var frei: float = h.free_rect().size.y if h != null and h.on else get_viewport().get_visible_rect().size.y
		var rest: float = frei - 34.0 - ((main.mehr.win as Control).get_combined_minimum_size().y - sc.custom_minimum_size.y)
		sc.custom_minimum_size.y = clampf(rest, 160.0, 720.0)
	main.mehr._place_win()


func _frei_knopf(W: float, fz: float) -> Control:
	"""«🥾 Frei erkunden»: a wide button with one line what it is"""
	var b := Button.new()
	b.name = "frei_erkunden"
	b.text = "🥾  " + T.t("Frei erkunden") + "  –  " + T.t("mit der eigenen Figur durch diese Welt: gehen, rennen, ducken, kriechen, klettern, schwimmen")
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size = Vector2(W, 48 if fz <= 1.0 else 56)
	b.add_theme_font_size_override("font_size", int(14 * fz))
	b.tooltip_text = T.t("Erkunden als Figur starten (zurück in den Mover: U)")
	b.pressed.connect(frei_erkunden)
	return b


func _frei_weiter() -> Array:
	"""[[id, text]] - «Weiter am gemerkten Ort (<Welt>)» and the start points other games offer (explore_person.extras)"""
	var out := []
	var ex = main.get("explore")
	if ex == null or ex.person == null or ex.person.extras == null:
		return out
	var o: Dictionary = ex.person.extras.ort()
	if not o.is_empty():
		out.append(["ort", T.t("Weiter am gemerkten Ort (%s)") % str(o.get("name", ""))])
	var sp: Dictionary = ex.person.extras.startpunkte()
	for id in sp:
		out.append([str(id), T.t("Frei erkunden ab: %s") % str(sp[id].get("name", id))])
	return out


func frei_erkunden() -> bool:
	close()
	return main.explore != null and main.explore.hell_beginnen()


func _head(t: String, fz: float) -> Label:
	var h := UI.heading(t)
	h.add_theme_font_size_override("font_size", int(12 * fz))
	if UI.kacheln:                                       # a heading like on the page
		h.text = t
		h.add_theme_font_override("font", UI.ka_font(true))
		h.add_theme_font_size_override("font_size", int(20 * fz))
		h.add_theme_color_override("font_color", UI.ka("txt"))
	return h


func badge_grid(W: float) -> Control:
	"""the badges (game and places) - shown in the Entdeckungsbuch (entdecken.gd), no longer on «Spielen»"""
	var g := GridContainer.new()
	g.columns = maxi(3, int(W / (86.0 if not UI.kacheln else 108.0)))
	if UI.kacheln:                                       # (a wide font of the computer: fewer in a row, every name in two lines)
		while g.columns > 2 and not _badges_passen(floorf((W - 6.0 * (g.columns - 1)) / g.columns)):
			g.columns -= 1
	g.add_theme_constant_override("h_separation", 6)
	g.add_theme_constant_override("v_separation", 6)
	for b in badges():
		var p := PanelContainer.new()
		var got := int(b.n) > 0
		p.add_theme_stylebox_override("panel", UI.box(UI.PANEL2 if got else UI.FIELD, UI.ACC if got else UI.LINE, 10, 4, 1))
		if UI.kacheln:                                   # Nr. sim-35: plain tiles, three on a phone
			var ks := UI.ka_box("panel", UI.KA_RUND, 4)
			ks.content_margin_left = 0
			ks.content_margin_right = 0
			p.add_theme_stylebox_override("panel", ks)
			p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		p.custom_minimum_size = Vector2(80, 0)
		p.tooltip_text = str(b.name) + (" × %d" % int(b.n) if got and b.kind == "game" else "") + ("" if got else " – " + T.t("noch nicht"))
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", 0)
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.add_child(v)
		var e := Label.new()
		e.text = str(b.sym) if got else "?"
		e.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		e.add_theme_font_size_override("font_size", 18)
		e.add_theme_color_override("font_color", UI.TXT if got else (Color(UI.MUT, 0.6) if not UI.kacheln else UI.MUT))
		v.add_child(e)
		var n := UI.small(str(b.name), UI.TXT if got else UI.MUT)
		n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		n.add_theme_font_size_override("font_size", 10 if not UI.kacheln else 11)
		n.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # lange Namen auf zwei Zeilen statt abgeschnitten
		n.custom_minimum_size = Vector2(72, 0)
		v.add_child(n)
		g.add_child(p)
	return g


func _badges_passen(w: float) -> bool:
	var f := UI.apple_font()
	for b in badges():
		if f.get_multiline_string_size(str(b.name), HORIZONTAL_ALIGNMENT_CENTER, w, 11).y > f.get_height(11) * 2.5:
			return false
	return true


func _chapter_row(c: Dictionary, W: float) -> Control:
	var p := PanelContainer.new()
	var schmal := W < 480.0                                # (a phone held upright: the button under the text)
	var rand := 74.0 if schmal else 230.0
	var cur: bool = c.current
	p.add_theme_stylebox_override("panel", UI.box(UI.PANEL2 if c.state != "locked" and c.state != "soon" else UI.FIELD, UI.ACC if cur else UI.LINE, 12, 8, 1))
	p.custom_minimum_size = Vector2(W, 0)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	p.add_child(h)
	var num := Label.new()
	num.text = str(c.n)
	num.custom_minimum_size = Vector2(26, 26)
	num.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	num.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	num.add_theme_font_override("font", UI.heading_font())
	num.add_theme_font_size_override("font_size", 16)
	num.add_theme_color_override("font_color", UI.ACC if c.state in ["open", "new"] else (UI.GRN if c.state == "done" else UI.MUT))
	num.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(num)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	var tl := HBoxContainer.new()
	tl.add_theme_constant_override("separation", 6)
	v.add_child(tl)
	var t := Label.new()
	t.text = str(c.name)
	t.add_theme_font_override("font", UI.heading_font())
	t.add_theme_font_size_override("font_size", 14)
	t.add_theme_color_override("font_color", UI.MUT if c.state in ["locked", "soon"] else UI.TXT)
	tl.add_child(t)
	var chip: Array = {"new": [T.t("Neu"), UI.ACC], "done": [T.t("✓ Geschafft"), UI.GRN], "locked": [T.t("Gesperrt"), UI.MUT],
			"soon": [T.t("Kommt bald"), UI.MUT], "open": [T.t("Hier bist du") if cur else "", UI.ACC]}.get(c.state, ["", UI.MUT])
	if cur and c.state != "open":
		chip = [str(chip[0]) + " · " + T.t("Hier bist du"), chip[1]]
	if str(chip[0]) != "":
		var ch := UI.small(str(chip[0]), chip[1])
		ch.autowrap_mode = TextServer.AUTOWRAP_OFF
		ch.add_theme_font_size_override("font_size", 11)
		tl.add_child(ch)
	var sh := UI.small(str(c.short), UI.MUT)
	sh.custom_minimum_size = Vector2(W - rand, 0)
	v.add_child(sh)
	var prog := ""
	if c.state == "soon":
		prog = T.t("Dieser Ort kommt mit einer nächsten Version.")
	elif c.state == "locked":
		prog = T.t("Öffnet sich, wenn der Ort davor zur Hälfte entdeckt ist.")
	elif int(c.total) > 0:
		prog = T.t("%d von %d entdeckt", [int(c.found), int(c.total)])
	elif c.visited:
		prog = T.t("Hier gibt es (noch) nichts zu entdecken.")
	else:
		prog = T.t("Noch nicht besucht – was es zu entdecken gibt, zeigt sich vor Ort.")
	var ph := HBoxContainer.new()
	ph.add_theme_constant_override("separation", 8)
	v.add_child(ph)
	var pl := UI.small(prog, UI.TXT if int(c.total) > 0 else UI.MUT)
	pl.custom_minimum_size = Vector2(W - rand - (130.0 if int(c.total) > 0 else 0.0), 0)
	ph.add_child(pl)
	if int(c.total) > 0:
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(120, 6)
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.max_value = float(c.total)
		bar.value = float(c.found)
		ph.add_child(bar)
	var b := Button.new()
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.custom_minimum_size = Vector2(150, 34)
	if c.state in ["locked", "soon"]:
		b.text = T.t("Gesperrt") if c.state == "locked" else T.t("Kommt bald")
		b.disabled = true
	else:
		b.text = T.t("Weiter entdecken") if cur else T.t("Hinreisen")
		if not cur:
			UI.primary(b)
		var id: String = c.id
		b.pressed.connect(func(): start_adventure(id))
	(v if schmal else h).add_child(b)
	return p


# ---- /control {"action": "spielbereich", …} ---------------------------------------------------------------------------------
func control(d: Dictionary) -> Dictionary:
	match str(d.get("do", "info")):
		"open":
			open()
		"close":
			close()
		"frei_ab":                                     # Etappe 4: «ort» or a start point
			close()
			var ok2: bool = main.explore != null and main.explore.hell_beginnen(str(d.get("id", "ort")))
			return {"ok": ok2, "explore": main.explore.state() if main.explore != null else {}}
		"frei":                                        # «🥾 Frei erkunden» (explore_person.gd)
			var ok_ := frei_erkunden()
			return {"ok": ok_, "explore": main.explore.state() if main.explore != null else {}}
		"start":
			var r := start_adventure(str(d.get("id", "")))
			r.merge(info())
			return r
		"seen":                                        # MoveEye showed its tab: Blinki's joy counts as seen there too
			var r := info()
			blinki(true)
			return r
		"reset":                                       # tests: only the state of the play area (not the discoveries)
			reset()
		"stories":                                     # Geschichten-Menü: the cards (as MoveEye shows them)
			return {"ok": true, "stories": regal.stories(), "resume": regal.resume_info(), "start": regal.gs_info()}
		"story":                                       # a button of a card: weiter | neu | slots | unlock
			match str(d.get("what", "weiter")):
				"neu":
					return regal.neu(str(d.get("id", "")))
				"slots":
					regal.open_slots()
					return regal.gs_info()
				"unlock":
					regal.unlock(str(d.get("id", "")))
					return {"ok": true}
				"kapitel", "kapitel1", "kapitel2", "kapitel3", "kapitel4", "kapitel5", "ganz":   # the chapter chooser of the card (22.11.2026)
					var w := str(d.get("what", ""))
					var n := 1 if w == "ganz" else (int(w.substr(7)) if w.length() > 7 else int(d.get("n", 1)))
					regal._close_play()
					regal.kapitel_starten(n)
					return {"ok": true, "kapitel": n}
				"trailer":                                 # «Trailer ansehen» (trailer.gd), wie der Knopf auf der Karte
					regal.trailer(str(d.get("id", "")))
					return {"ok": true}
			return regal.weiter(str(d.get("id", "")))
		"gs":                                          # a button of the common start (tests)
			return regal.gs(d)
	return info()
