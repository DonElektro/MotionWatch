extends PanelContainer
## «Neu in dieser Version» (3D-3.82; neu gebaut für Sim 3.130.0, Besitzer 23.12.2026 15:24, gleich wie MoveEye 5.27.0 Teil 137):
## Jede grosse Neuerung ist eine Zeile: antippen öffnet das Ziel und setzt ein ✓. Das Fenster kommt auf der Startansicht wieder, bis
## alle Zeilen ein ✓ haben oder «OK, alles gesehen» getippt ist; «Später» (Esc, daneben tippen, close) schliesst nur. Kleines steht als
## kurzer Text ohne Link darunter, ältere ausgelassene Versionen sind zugeklappt. Nie mitten in einem Spiel, einer Geschichte oder einer
## Aufnahme (startansicht()). Browser-Demo: kein Fenster.
## Texte und Ziele: res://ui_gemeinsam.json «neu_punkte» -> «sim» und res://inhalte/neu_punkte.json «sim» (ab 3.131.0: braucht kein
## MoveEye-Release, gilt bei gleicher Version), 5 Sprachen, Test werkzeuge/neu_sim_test.gd. Eine Version ohne Eintrag
## dort (z. B. X.Y.1) zeigt den Text aus neu_data.gd («Lies mich.txt»). Ziele: sim_einstellung (Karte aufklappen und hervorheben),
## sim_menue «Gruppe/Teil», sim_aktion (eine Aktion von main_steuerung). Gemerkt: main.news_seen (erledigt bis), main.news_ticks
## («Version:id,…»), main.news_popup (Schalter unter Updates) - alle in KEEP.
## Schalter main.news_links (auto | on | off, Entwickler-Fenster, mit MoveEye geteilt); auto = Projektschalter
## «projekt_veroeffentlicht» (false: an, true: aus). Aus = Texte ohne Link und ohne ✓.

var main
var ver := ""                          # Tests: diese Version statt main.VERSION
var _box: VBoxContainer
var _bg: ColorRect = null              # der abgedunkelte Hintergrund: daneben tippen = «Später»
var _scroll: ScrollContainer = null
var _list: VBoxContainer = null
var _kreise := {}                      # id -> der Kreis der Zeile (leer / ✓)
var _zeilen := {}                      # id -> der Knopf der Zeile
var _breit: Array = []                 # [Label, Abzug]: die Breite folgt dem Bild
var _hoch: Array = []                  # [Knopf, Inhalt]: die Höhe folgt dem Text
var _reihe: Array = []                 # alle Knöpfe von oben nach unten (Tastatur, Controller)
var _auf := {}                         # ältere Versionen: Version -> aufgeklappt
var _wartet := false                   # kommt, sobald die Startansicht frei ist
var _weg_noetig := false               # nach einem Link: erst muss die Startansicht verlassen worden sein
var _frei_s := 0.0
var _takt := 0.0
static var _eig := {}
static var _eig_da := false
var _sprache := -1
var _bilder := 0
var _ruhig := 0                        # so viele Bilder gleich gross: erst dann sichtbar (die Texte brechen über 2–3 Bilder um)

const UI = preload("res://scripts/ui_style.gd")
const Data = preload("res://scripts/neu_data.gd")
const UG = preload("res://scripts/ui_gemeinsam.gd")
const AB = preload("res://scripts/abgleich.gd")
const V = preload("res://scripts/versionen.gd")
const T = preload("res://scripts/i18n.gd")
const KF = preload("res://scripts/kachel_fenster.gd")
const EIGENE := "res://inhalte/neu_punkte.json"   # only in the simulator, not embedded in MoveEye
const SIM_KEYS := ["sim_einstellung", "sim_menue", "sim_aktion"]
const MAX := 6                         # so viele Versionen X.Y höchstens
const BREIT := 520.0
const TAP := 44.0
const RUHE_S := 2.0                    # so lange muss die Startansicht nach einem Link wieder frei sein


# ---- was ist neu -----------------------------------------------------------------------------------------------------------
func version() -> String:
	return ver if ver != "" else str(main.VERSION)


static func punkte() -> Dictionary:
	var np = UG.data().get("neu_punkte", {})
	var z = np.get("sim", {}) if typeof(np) == TYPE_DICTIONARY else {}
	var out: Dictionary = z.duplicate() if typeof(z) == TYPE_DICTIONARY else {}
	out.merge(_eigene(), true)
	return out


static func _eigene() -> Dictionary:
	"""the entries of the simulator's own file (read once)"""
	if not _eig_da:
		_eig_da = true
		var d = JSON.parse_string(FileAccess.get_file_as_string(EIGENE)) if FileAccess.file_exists(EIGENE) else null
		if typeof(d) == TYPE_DICTIONARY and typeof(d.get("sim")) == TYPE_DICTIONARY:
			_eig = d["sim"]
	return _eig


static func _tx(d) -> String:
	if typeof(d) != TYPE_DICTIONARY:
		return ""
	return str(d.get(T.lang(), d.get("de", "")))


static func links_on(m) -> bool:
	"""«Links zu Neuerungen»: own choice, otherwise the project switch (not published = on)"""
	var v := str(m.get("news_links")) if m != null and m.get("news_links") != null else "auto"
	if v == "on" or v == "off":
		return v == "on"
	return not bool(UG.data().get("projekt_veroeffentlicht", false))


static func hat_ziel(z) -> bool:
	if typeof(z) != TYPE_DICTIONARY:
		return false
	for k in SIM_KEYS:
		if z.has(k) and str(z[k]) != "":
			return true
	return false


func _versionen(seen: String) -> Array:
	"""all versions after «seen» up to this one, newest first; never seen any = only the versions X.Y of this one"""
	var notiz := {}
	for e in Data.LOG:
		notiz[str(e[0])] = str(e[1])
	var alle := {}
	for v in notiz.keys() + punkte().keys():
		alle[str(v)] = true
	var cur := version()
	var ck: Array = V.key(cur)
	var out := []
	for v in alle:
		var k: Array = V.key(v)
		if V.newer(v, cur) or (seen != "" and not V.newer(v, seen)) or (seen == "" and (k[0] != ck[0] or k[1] != ck[1])):
			continue
		out.append(v)
	out.sort_custom(func(a, b): return V.newer(a, b))
	return out


func groups(seen: String, vs := []) -> Array:
	"""[{v, rows: [{id, name, text, link, ziel, ok}], small: [text]}], newest first, one per X.Y (vs: just these versions)"""
	var notiz := {}
	for e in Data.LOG:
		notiz[str(e[0])] = str(e[1])
	var ticks := _ticks()
	var fertig: bool = str(main.news_seen) == version()
	var an := links_on(main)
	var out := []
	for v in (vs if not vs.is_empty() else _versionen(seen)):
		var k: Array = V.key(v)
		if out.is_empty() or V.key(out[-1]["v"]).slice(0, 2) != k.slice(0, 2):
			if out.size() == MAX:
				break
			out.append({"v": str(v), "rows": [], "small": []})
		var g: Dictionary = out[-1]
		var e: Dictionary = punkte().get(v, {})
		for p in e.get("punkte", []):
			var id := "%s:%s" % [v, p.get("id", "")]
			g["rows"].append({"id": id, "name": _tx(p.get("name")), "text": _tx(p.get("text")), "link": _tx(p.get("link")),
					"ziel": p.get("ziel", {}) if an and hat_ziel(p.get("ziel")) else {}, "ok": fertig or id in ticks})
		if e.has("klein"):
			g["small"].append(_tx(e["klein"]))
		elif e.is_empty() and notiz.has(v):
			g["small"].append(notiz[v])
	return out


func offen() -> Array:
	"""what is not done yet"""
	return [] if str(main.news_seen) == version() else groups(str(main.news_seen))


func _ticks() -> Array:
	return Array(str(main.news_ticks).split(",", false))


func _haken(id: String) -> void:
	"""✓ for one row; the last one = this version is done"""
	var ids := []
	for g in offen():
		for r in g["rows"]:
			ids.append(r["id"])
	if not id in ids:
		return
	var t := _ticks()
	if not id in t:
		t.append(id)
	t = t.filter(func(x): return x in ids)              # old ones go by themselves
	main.news_ticks = ",".join(t)
	main._settings_dirty = true
	if t.size() == ids.size():
		erledigt()


func erledigt() -> void:
	"""«OK, alles gesehen» or every row ticked: this version does not come again"""
	main.news_seen = version()
	main.news_ticks = ""
	main._settings_dirty = true
	_wartet = false


# ---- die Startansicht ------------------------------------------------------------------------------------------------------
func startansicht() -> bool:
	"""the main view with nothing over it: no game, story, test, recording, no other window"""
	if main.kids_on or main.busy_with() != "" or main.busy_reply() != null:
		return false
	if main.recorder != null and main.recorder.recording:
		return false
	if main.explore != null and bool(main.explore.on):
		return false
	if main.game != null and main.game.open:
		return false
	if main.replay != null and main.replay.on:
		return false
	if main.localplay != null and main.localplay.active:
		return false
	if main.mehr != null and (main.mehr.win != null or (main.mehr.tour != null and main.mehr.tour.active)):
		return false
	for n in ["gamewiz", "karte", "templates", "inventar", "home_editor", "planner", "pruef"]:
		var w = main.get(n)
		if w is CanvasItem and is_instance_valid(w) and w.is_visible_in_tree():
			return false
	var h = main.handy
	if h != null and h.on and (h.cur != "" or h.big_id != "" or h.panel_x.visible):
		return false
	var k = main.kit
	if k != null and is_instance_valid(k) and (k.waehler_offen() or k._start_karte_offen):
		return false
	var vf = preload("res://scripts/maggie_vorfuehrung.gd").inst(main, false)
	if vf != null and vf.laeuft:
		return false
	for c in main.get_children():                       # lab and workshop are made at their first use - do not make them here
		var sk = c.get_script()
		if sk != null and str(sk.resource_path).get_file() in ["roboter_labor.gd", "werkstatt.gd"] and c.is_open():
			return false
	if main.mini_box != null and bool(main.mini_box.mini):   # the small box is no window over the view: it is there after «Vergrössern»
		return true
	return visible or main.waechter == null or not main.waechter.big_open


func check() -> void:
	"""at the start: comes on the start view until everything is seen"""
	if str(main.news_seen) == version() or not main.news_popup or OS.has_feature("web"):   # Browser-Demo: kein Versions-Fenster
		return
	if offen().is_empty():
		erledigt()
		return
	_wartet = true
	_weg_noetig = false
	_frei_s = RUHE_S                                    # at the start without a pause
	_takt = 0.5
	_warten(0.0)


func _warten(dt: float) -> void:
	if not main.news_popup or str(main.news_seen) == version():
		_wartet = false
		return
	if not startansicht():
		_weg_noetig = false
		_frei_s = 0.0
		return
	_frei_s += dt
	if not _weg_noetig and _frei_s >= RUHE_S:
		show_news()


# ---- eine Zeile antippen ---------------------------------------------------------------------------------------------------
func tap(id: String) -> Dictionary:
	"""a row: the window closes, its place opens, ✓ - and the window waits for the start view"""
	for g in groups("", [id.get_slice(":", 0)]):
		for r in g["rows"]:
			if r["id"] == id and not (r["ziel"] as Dictionary).is_empty():
				var wieder := visible
				_zu()
				var res := springen(r["ziel"])
				if not bool(res.get("ok", false)):
					main.start_info = str(res.get("error", ""))
					if wieder:
						show_news()
					return res
				_haken(id)
				if str(main.news_seen) != version() and main.news_popup:
					_wartet = true
					_weg_noetig = true
					_frei_s = 0.0
				return res
	return {"ok": false, "error": "no link " + id}


func springen(z: Dictionary) -> Dictionary:
	if typeof(z.get("sim_aktion")) == TYPE_DICTIONARY:
		var r = main.control(z["sim_aktion"])
		if typeof(r) == TYPE_DICTIONARY and r.get("ok", true) == false:
			return {"ok": false, "error": str(r.get("error", ""))}
		return {"ok": true, "to": "aktion"}
	if str(z.get("sim_einstellung", "")) != "":
		return goto_setting(str(z["sim_einstellung"]))
	if str(z.get("sim_menue", "")) != "":
		return goto_menu(str(z["sim_menue"]))
	return {"ok": false, "error": "no target"}


func _bedienfeld() -> void:
	main.mehr.bedienfeld()                              # (phone: «Alle Einstellungen» with its ✕)
	if main.search_in != null and main.search_in.text != "":   # Nr. sim-63: mit Suchtext stünde alles am Platz statt auf Seiten
		main.search_in.text = ""
		main._search("")


func goto_setting(id: String) -> Dictionary:
	"""open the card (and part) of a setting, scroll there and mark it; hidden in «Einfach»: the search field finds it"""
	var c = null
	for x in main.controls:
		if str(x.id) == id:
			c = x
			break
	if c == null:
		return {"ok": false, "error": "unknown setting " + id}
	if c.extra.get("devwin", false):
		return main.dev_window("schalter")
	_bedienfeld()
	var it = null
	for x in main.ui_items:
		if str(x[1]) == str(c.label):
			it = x
			break
	if it == null:
		return {"ok": false, "error": "not in the panel " + id}
	_open_item(it)
	if not (it[0] as Control).is_visible_in_tree() and main.search_in != null:
		main.search_in.text = str(c.label)                # e.g. a «Experte» setting while «Einfach» is on
		main._search(str(c.label))
	_mark(it[0])
	return {"ok": true, "to": "setting", "id": id, "visible": (it[0] as Control).is_visible_in_tree()}


func _open_item(it: Array) -> void:
	var body: Control = it[3]
	if body.has_meta("card"):
		(body.get_meta("card") as Control).visible = true
	UI.set_open(body, true)
	if it.size() > 4 and it[4] != it[3]:
		var sb: Control = it[4]
		if sb.has_meta("wrap"):
			(sb.get_meta("wrap") as Control).visible = true
		UI.set_sub_open(sb, true)
		if sb.has_meta("outer"):
			UI.set_sub_open(sb.get_meta("outer"), true)


func goto_menu(path: String) -> Dictionary:
	"""«Gruppe/Teil»: open the card and its part, scroll there and mark it"""
	var parts := path.split("/")
	var body = main.group_bodies.get(parts[0], null)
	if body == null:
		return {"ok": false, "error": "unknown group " + parts[0]}
	_bedienfeld()
	if main.get("seiten") != null:                       # Nr. sim-63: alles am Platz, sonst findet is_ancestor_of den Teil nicht
		main.seiten.heim()
	if (body as Control).has_meta("card"):
		((body as Control).get_meta("card") as Control).visible = true
	UI.set_open(body, true)
	var mark: Control = body
	var sb_offen: Control = null
	if parts.size() > 1:
		for sb in main.sub_bodies:
			if is_instance_valid(sb) and str(sb.get_meta("title", "")) == parts[1] and (body as Control).is_ancestor_of(sb):
				mark = sb.get_meta("wrap") if sb.has_meta("wrap") else sb
				mark.visible = true
				UI.set_sub_open(sb, true)
				sb_offen = sb
				break
	if main.get("seiten") != null and main.seiten.offen(sb_offen if sb_offen != null else body):
		mark = sb_offen if sb_offen != null else body      # Nr. sim-63: der Teil ist jetzt selbst die Seite
	_mark(mark)
	return {"ok": true, "to": "menu", "path": path, "found": sb_offen != null or parts.size() == 1}


func _mark(w: Control) -> void:
	"""scroll to it and let it light up three times (like the marked row in MoveEye)"""
	if w == null or not is_instance_valid(w):
		return
	var tw := w.create_tween()
	for i in 3:
		tw.tween_property(w, "modulate", Color(1.5, 1.35, 0.7), 0.35)
		tw.tween_property(w, "modulate", Color(1, 1, 1), 0.35)
	await get_tree().process_frame
	await get_tree().process_frame
	if not is_instance_valid(w) or w.has_meta("auf_seite"):   # (eine ganze Seite beginnt oben)
		return
	var p := w.get_parent()
	while p != null and not (p is ScrollContainer):
		p = p.get_parent()
	if p != null:
		(p as ScrollContainer).ensure_control_visible(w)


func pick(vs) -> Array:
	"""the groups of these versions (for tests and «show»: empty = the usual choice)"""
	return groups("", vs) if typeof(vs) == TYPE_ARRAY and not vs.is_empty() else []


# ---- das Fenster -----------------------------------------------------------------------------------------------------------
func _ready() -> void:
	visible = false
	add_theme_stylebox_override("panel", UI.box(Color(UI.BG, 0.98), UI.LINE, 16, 14, 1))
	_box = VBoxContainer.new()
	_box.add_theme_constant_override("separation", 8)
	add_child(_box)
	_bg = ColorRect.new()
	_bg.name = "news_bg"
	_bg.color = Color(0, 0, 0, 0.55)
	_bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	_bg.visible = false
	_bg.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
			close(false))
	get_parent().add_child.call_deferred(_bg)


var _gezeigt := []                     # the groups shown now


func stil_neu() -> void:
	"""after «Stil» or Hell / Dunkel changed: the open window again, in the style of now"""
	add_theme_stylebox_override("panel", UI.ka_box("bg", UI.KA_RUND, 14) if UI.kacheln else UI.box(Color(UI.BG, 0.98), UI.LINE, 16, 14, 1))
	if main.mehr != null:
		main.mehr.farben.register(self, "kacheln")
	if visible:
		show_news(_gezeigt)


func _kopf_kacheln() -> void:
	"""«Kacheln»: the title with the round × («Später») beside it"""
	var hd := HBoxContainer.new()
	hd.name = "neu_kopf"
	var l := KF.titel(AB.txt("neu_titel"))
	l.add_theme_font_size_override("font_size", 22)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hd.add_child(l)
	hd.add_child(KF.zu_knopf(func(): close(false)))
	_box.add_child(hd)


func _balken() -> float:
	"""the room the scroll bar of the list takes"""
	return 14.0 + (UI.KA_LUFT if UI.kacheln else 0.0)


func show_news(gs := []) -> void:
	"""gs empty: what is not done yet, otherwise (button «Was ist neu?») this version"""
	if gs.is_empty():
		gs = offen()
	if gs.is_empty():
		gs = groups("")
	if gs.is_empty():
		return
	_gezeigt = gs
	_wartet = false
	_sprache = T.version
	for c in _box.get_children():
		_box.remove_child(c)
		c.queue_free()
	_kreise = {}
	_zeilen = {}
	_breit = []
	_hoch = []
	_reihe = []
	if UI.kacheln:
		_kopf_kacheln()
	_box.add_child(UI.small(T.t("Simulator") + " " + str(gs[0]["v"])))
	if not UI.kacheln:
		var t := Label.new()
		t.text = AB.txt("neu_titel")
		t.add_theme_font_override("font", UI.heading_font())
		t.add_theme_font_size_override("font_size", 20)
		_text(t, 0.0)
		_box.add_child(t)
	if _hat_links(gs[0]):
		var n := UI.small(_zaehler(gs[0]))
		n.name = "neu_zaehler"
		_box.add_child(n)
	_scroll = ScrollContainer.new()                     # the list scrolls: OK is always reachable (Besitzer 31.10.)
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL   # the rows as wide as the window
	_list.add_theme_constant_override("separation", 8)
	_scroll.add_child(_list)
	_box.add_child(_scroll)
	_gruppe(_list, gs[0])
	for g in gs.slice(1):
		_alte(g)
	var ok := Button.new()
	ok.name = "neu_ok"
	ok.text = AB.txt("neu_ok")
	ok.custom_minimum_size.y = 48
	UI.primary(ok)
	ok.pressed.connect(func(): erledigt(); _zu())
	_box.add_child(ok)
	var sp := Button.new()
	sp.name = "neu_spaeter"
	sp.text = AB.txt("neu_spaeter")
	sp.flat = true
	sp.custom_minimum_size.y = TAP
	sp.set_meta("schliessen", true)                     # fenster_waechter.gd: this is the close button
	sp.pressed.connect(func(): close(false))
	_box.add_child(sp)
	_reihe += [ok, sp]
	_nachbarn()
	visible = true
	if _bg.get_parent() == get_parent():
		get_parent().move_child(_bg, -1)
	_bg.visible = true
	get_parent().move_child(self, -1)
	modulate.a = 0.0
	_ruhig = 0
	_bilder = 0
	_layout()


func _hat_links(g: Dictionary) -> bool:
	return g["rows"].any(func(r): return not (r["ziel"] as Dictionary).is_empty())


func _zaehler(g: Dictionary) -> String:
	return T.fill(AB.txt("neu_gesehen"), {"a": g["rows"].filter(func(r): return r["ok"]).size(), "b": g["rows"].size()})


func _text(l: Label, ab: float) -> void:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_breit.append([l, ab])


func _gruppe(in_: Control, g: Dictionary) -> void:
	for r in g["rows"]:
		in_.add_child(_zeile(r))
	if not g["small"].is_empty():
		if not g["rows"].is_empty():
			var h := UI.small(AB.txt("neu_klein"))
			_text(h, _balken())
			in_.add_child(h)
		for x in g["small"]:
			var l := UI.small(x, UI.TXT)
			l.add_theme_font_size_override("font_size", 13)
			_text(l, _balken())
			in_.add_child(l)


func _zeile(r: Dictionary) -> Control:
	"""circle (empty / ✓), bold name, short text, blue link - the whole row is one button"""
	var link: bool = not (r["ziel"] as Dictionary).is_empty()
	var hb := HBoxContainer.new()
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hb.add_theme_constant_override("separation", 12)
	if link:
		var k := Control.new()
		k.custom_minimum_size = Vector2(26, 26)
		k.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		k.mouse_filter = Control.MOUSE_FILTER_IGNORE
		k.set_meta("ok", bool(r["ok"]))
		k.draw.connect(_kreis.bind(k))
		hb.add_child(k)
		_kreise[r["id"]] = k
	var col := VBoxContainer.new()
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	col.add_theme_constant_override("separation", 2)
	hb.add_child(col)
	var ab := _balken() + 24.0 + (38.0 if link else 0.0)
	for e in [[r["name"], 16 if not UI.kacheln else 17, UI.TXT, true], [r["text"], 13, UI.MUT, false], [r["link"] if link else "", 14, UI.ACC, false]]:
		if str(e[0]) == "":
			continue
		var l := Label.new()
		l.text = str(e[0])
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_theme_font_size_override("font_size", int(e[1]))
		l.add_theme_color_override("font_color", e[2])
		if e[3]:
			l.add_theme_font_override("font", UI.heading_font() if not UI.kacheln else UI.ka_font(true))
		_text(l, ab)
		col.add_child(l)
	if not link:
		var pc := PanelContainer.new()
		pc.add_theme_stylebox_override("panel", UI.box(UI.PANEL2, UI.LINE, 12, 10))
		pc.add_child(hb)
		return pc
	var b := Button.new()
	b.name = "neu_zeile"
	b.mouse_filter = Control.MOUSE_FILTER_PASS          # wiping scrolls the list
	b.add_theme_stylebox_override("normal", UI.box(UI.PANEL2, UI.LINE, 12, 10))
	var f := UI.box(Color(0, 0, 0, 0), UI.ACC, 12, 10, 2)
	f.draw_center = false
	b.add_theme_stylebox_override("focus", f)
	b.set_meta("id", r["id"])
	b.add_child(hb)
	hb.set_anchors_preset(Control.PRESET_FULL_RECT)
	hb.offset_left = 12
	hb.offset_right = -12
	hb.offset_top = 10
	hb.offset_bottom = -10
	b.pressed.connect(func(): tap(str(r["id"])))
	_hoch.append([b, hb])
	_zeilen[r["id"]] = b
	_reihe.append(b)
	return b


func _kreis(k: Control) -> void:
	var m := k.size / 2.0
	if bool(k.get_meta("ok", false)):
		k.draw_circle(m, 12.0, UI.farbe("grn"))
		k.draw_polyline(PackedVector2Array([m + Vector2(-5.5, 0.5), m + Vector2(-1.5, 4.5), m + Vector2(6, -4.5)]), Color.WHITE, 2.5, true)
	else:
		k.draw_arc(m, 11.0, 0.0, TAU, 40, UI.farbe("mut"), 2.0, true)


func _alte(g: Dictionary) -> void:
	"""an older version that was left out: folded, its head opens it"""
	var v := str(g["v"])
	var b := Button.new()
	b.name = "neu_alt"
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.mouse_filter = Control.MOUSE_FILTER_PASS
	b.custom_minimum_size.y = TAP
	b.set_meta("v", v)
	_list.add_child(b)
	_reihe.append(b)
	var innen := VBoxContainer.new()
	innen.add_theme_constant_override("separation", 8)
	_gruppe(innen, g)
	_list.add_child(innen)
	var malen := func():
		var auf := bool(_auf.get(v, false))
		innen.visible = auf
		b.text = ("▾ " if auf else "▸ ") + T.t("Simulator") + " " + v + ("  ·  " + _zaehler(g) if _hat_links(g) else "")
	malen.call()
	b.pressed.connect(func():
		_auf[v] = not bool(_auf.get(v, false))
		malen.call()
		_nachbarn())


func _nachbarn() -> void:
	"""arrow keys / ✚ stay in the window, from top to bottom"""
	var l := _reihe.filter(func(b): return _aufgeklappt(b))
	for i in l.size():
		var b: Control = l[i]
		var o: Control = l[maxi(0, i - 1)]
		var u: Control = l[mini(l.size() - 1, i + 1)]
		b.focus_neighbor_top = b.get_path_to(o)
		b.focus_previous = b.focus_neighbor_top
		b.focus_neighbor_bottom = b.get_path_to(u)
		b.focus_next = b.focus_neighbor_bottom
		b.focus_neighbor_left = NodePath(".")
		b.focus_neighbor_right = NodePath(".")


func _aufgeklappt(b: Control) -> bool:
	var n: Node = b
	while n != null and n != self:
		if n is Control and not (n as Control).visible:
			return false
		n = n.get_parent()
	return true


func _input(ev: InputEvent) -> void:
	"""the first arrow key / Tab takes the keyboard into the window (Enter, Space and Esc as usual)"""
	if not visible or not is_visible_in_tree() or not (ev is InputEventKey) or not ev.pressed or _reihe.is_empty():
		return
	if not ev.keycode in [KEY_UP, KEY_DOWN, KEY_TAB] or (main.mehr != null and main.mehr.win != null):
		return
	var f := get_viewport().gui_get_focus_owner()
	if f == null or not is_ancestor_of(f):
		(_reihe[0] as Control).grab_focus()
		get_viewport().set_input_as_handled()


func _unhandled_input(ev: InputEvent) -> void:
	if visible and ev is InputEventKey and ev.pressed and not ev.echo and ev.keycode == KEY_ESCAPE:
		close(false)
		get_viewport().set_input_as_handled()


func _zu() -> void:
	visible = false
	if _bg != null:
		_bg.visible = false


func close(off := false) -> void:
	"""«Später»: only closed, nothing counts as seen - it comes again at the next start (off: /control, the switch under Updates)"""
	_zu()
	_wartet = false
	if off:
		main.news_popup = false
		main._settings_dirty = true


func weichen() -> void:
	"""something starts by itself (lab, story): away now, back when the start view is free again"""
	if visible or _wartet:
		_zu()
		_wartet = true
		_weg_noetig = true
		_frei_s = 0.0


func _layout() -> void:
	var fr: Rect2 = main.waechter.free_rect() if main.waechter != null else Rect2(Vector2.ZERO, get_viewport_rect().size)
	if main.handy != null and main.handy.on and not main.handy.landscape():   # upright: the hint «Schutz / Alarm» stays above the window
		fr = Rect2(fr.position + Vector2(0, 44), fr.size - Vector2(0, 44))
	var rand: float = get_theme_stylebox("panel").get_minimum_size().x
	var w := maxf(200.0, minf(BREIT, fr.size.x - 16.0) - rand)
	for e in _breit:
		if is_instance_valid(e[0]) and (e[0] as Control).custom_minimum_size.x != w - float(e[1]):
			(e[0] as Control).custom_minimum_size.x = w - float(e[1])
	for e in _hoch:
		if is_instance_valid(e[0]):
			(e[0] as Control).custom_minimum_size.y = maxf(TAP, (e[1] as Control).get_combined_minimum_size().y + 20.0)
	var rest := _box.get_combined_minimum_size().y - _scroll.get_combined_minimum_size().y
	var hoch := _list.get_combined_minimum_size().y
	var platz := maxf(80.0, fr.size.y - 16.0 - rest - get_theme_stylebox("panel").get_minimum_size().y)
	_scroll.custom_minimum_size = Vector2(w, minf(hoch, platz))
	size = get_combined_minimum_size()
	position = (fr.position + (fr.size - size) / 2.0).floor()


func _process(dt: float) -> void:
	if _bg != null and _bg.visible != visible:          # hidden from outside (B on the controller, tests)
		_bg.visible = visible
	if visible:
		if _sprache != T.version:
			show_news()
		var vorher := size
		_layout()
		if modulate.a < 1.0:
			_bilder += 1
			_ruhig = _ruhig + 1 if size == vorher else 0
			if _ruhig >= 3 or _bilder >= 20:
				modulate.a = 1.0
		return
	if _wartet:
		_takt -= dt
		if _takt <= 0.0:
			_takt = 0.5
			_warten(0.5)


func info() -> Dictionary:
	var gs := offen()
	return {"visible": visible, "seen": main.news_seen, "ticks": _ticks(), "popup": main.news_popup, "wartet": _wartet,
			"entries": gs.map(func(g): return g["v"]), "links_on": links_on(main), "news_links": str(main.get("news_links")),
			"rows": _zeilen.keys() if visible else [], "start": startansicht()}
