extends PanelContainer
## «Feedback» im Roboter-Labor im Browser (Besitzer, Fragebogen 29.11.2026 00:25): Art Fehler / Wunsch / Lob / Frage,
## «Wie zufrieden?» 1–5 Sterne, Nachricht, Kontakt freiwillig, Bildschirmfoto freiwillig (die Labor-Ansicht als kleines JPEG).
## Weg: über die MoveEye beim Host (Host-Modus, MoveEye Teil 639zzzzw / 639zzzzw_labor_feedback): POST an
##   <Herkunft dieser Seite>/demo/api/labor/feedback  – dieselbe Regel wie der Web-Simulator (wss://<Herkunft>/demo/simtun),
## also nichts einzustellen und kein Geheimnis hier: die Seite kennt KEINE Push-Adresse (darum nicht feedback.gd des
## Simulators, der den Entwickler-Kanal kennt). MoveEye prüft Herkunft, Grössen, Spam-Bremse und schickt es wie jede
## Rückmeldung weiter (370 feedback_send). Ohne erreichbare MoveEye: «später nochmals versuchen» (nichts wird hier gespeichert).
## Angelegt von roboter_labor.gd (Knopf «Feedback» im Kopf, nur auf der eigenen Labor-Seite, labor_web.gd).
## Tests: werkzeuge/roboter_feedback_test.gd (nachgestellter Server); --labor-fb-url http://127.0.0.1:PORT/… (nur lokal).

const T = preload("res://scripts/i18n.gd")
const UI = preload("res://scripts/ui_style.gd")
const KF = preload("res://scripts/kacheln_fenster.gd")
const Icons = preload("res://scripts/mehr_icons.gd")
const PATH := "/demo/api/labor/feedback"
const KINDS := [["bug", "Fehler", "bug"], ["idea", "Wunsch", "bulb"], ["praise", "Lob", "star"], ["question", "Frage", "question"]]
const SHOT_W := 640                      # px - the lab view, small
const SHOT_MAX := 200 * 1024             # bytes of the JPEG (MoveEye takes up to 350 KB)
const TEXT_MAX := 2000
const YEL := Color("#f5c542")
const MELDUNG := {
	"ok": "Danke! Die Nachricht ist unterwegs.",
	"short": "Bitte schreib ein paar Wörter.",
	"rate": "Zu viele Nachrichten – bitte später nochmals versuchen.",
	"big": "Die Nachricht ist zu lang.",
	"shot": "Das Bildschirmfoto ging nicht mit – bitte ohne Bild senden.",
	"weg": "MoveEye ist gerade nicht erreichbar – bitte später nochmals versuchen.",
}

var labor                                # roboter_labor.gd
var test_url := ""
var _kind := "idea"
var _kind_btns := {}
var _stars := 0
var _star_ics := []
var _text: TextEdit
var _contact: LineEdit
var _shot: CheckBox
var _prev: TextureRect
var _status: Label
var _send_b: Button
var _http: HTTPRequest
var _img: Image = null
var busy := false
var last := {}                           # tests: {"url", "body" (Dictionary), "code", "status"}


func _ready() -> void:
	visible = false
	var a := OS.get_cmdline_args() + OS.get_cmdline_user_args()
	var ai := a.find("--labor-fb-url")
	if ai >= 0 and ai + 1 < a.size() and (a[ai + 1].begins_with("http://127.0.0.1") or a[ai + 1].begins_with("http://localhost")):
		test_url = a[ai + 1]
	add_theme_stylebox_override("panel", UI.box(Color(UI.PANEL, 0.99), UI.LINE, 16, 14, 1))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	add_child(box)
	var hd := HBoxContainer.new()
	hd.add_theme_constant_override("separation", 8)
	box.add_child(hd)
	hd.add_child(Icons.icon("chat", UI.TXT, 22.0))
	var tl := Label.new()
	tl.text = T.t("Feedback zum Roboter-Labor")
	tl.add_theme_font_override("font", UI.heading_font())
	tl.add_theme_font_size_override("font_size", 17)
	tl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	hd.add_child(tl)
	var x := Button.new()
	x.flat = true
	x.focus_mode = Control.FOCUS_NONE
	x.custom_minimum_size = Vector2(32, 32)
	x.tooltip_text = T.t("Schliessen (Esc)")
	var xi := Icons.icon("x", UI.MUT, 16.0)
	xi.position = Vector2(8, 8)
	x.add_child(xi)
	x.pressed.connect(close)
	hd.add_child(x)
	x.set_meta("k_x", true)
	KF.titel(tl)
	if labor != null and labor.get("main") != null:
		KF.fenster.call_deferred(labor.main, self, {})
	box.add_child(_wrap(UI.small(T.t("Fehler, Wünsche, Lob, Fragen – alles hilft. Die Nachricht geht über MoveEye anonym an den Entwickler: kein Name, keine Adresse, ausser du schreibst sie hinein."))))
	var seg := GridContainer.new()                     # 4 in a row on the PC, 2 × 2 on a phone (_place)
	seg.columns = 4
	seg.add_theme_constant_override("h_separation", 6)
	seg.add_theme_constant_override("v_separation", 6)
	box.add_child(seg)
	_kind_btns["_grid"] = seg
	for k in KINDS:
		var b := Button.new()
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.custom_minimum_size = Vector2(0, 36)
		b.focus_mode = Control.FOCUS_NONE
		var h := HBoxContainer.new()
		h.set_anchors_preset(Control.PRESET_FULL_RECT)
		h.alignment = BoxContainer.ALIGNMENT_CENTER
		h.mouse_filter = Control.MOUSE_FILTER_IGNORE
		h.add_theme_constant_override("separation", 5)
		var ki := Icons.icon(k[2], YEL if k[0] == "praise" else UI.TXT, 16.0)
		ki.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(ki)
		var l := Label.new()
		l.text = T.t(k[1])
		l.add_theme_font_size_override("font_size", 13)
		h.add_child(l)
		b.add_child(h)
		b.custom_minimum_size.x = h.get_combined_minimum_size().x + 16
		var kid: String = k[0]
		b.pressed.connect(func(): set_kind(kid))
		seg.add_child(b)
		_kind_btns[kid] = b
	var sr := HBoxContainer.new()
	sr.add_theme_constant_override("separation", 2)
	box.add_child(sr)
	var sl := UI.small(T.t("Wie zufrieden? (freiwillig)"))
	sl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sl.custom_minimum_size = Vector2(110, 0)
	sr.add_child(sl)
	for i in range(1, 6):
		var b := Button.new()
		b.flat = true
		b.focus_mode = Control.FOCUS_NONE
		b.custom_minimum_size = Vector2(34, 34)
		b.tooltip_text = "%d / 5" % i
		var ic := Control.new()
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		ic.position = Vector2(6, 6)
		ic.size = Vector2(22, 22)
		ic.set_meta("on", false)
		ic.draw.connect(func():
			ic.draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.1, 1.1))
			Icons.draw(ic, "star_on" if ic.get_meta("on") else "star", Vector2(10, 10), YEL)
			ic.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE))
		b.add_child(ic)
		b.pressed.connect(func(): set_stars(0 if _stars == i else i))
		_star_ics.append(ic)
		sr.add_child(b)
	_text = TextEdit.new()
	_text.placeholder_text = T.t("Deine Nachricht …")
	_text.custom_minimum_size = Vector2(0, 110)
	_text.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	box.add_child(_text)
	_contact = LineEdit.new()
	_contact.placeholder_text = T.t("Kontakt für eine Antwort (freiwillig)")
	_contact.max_length = 120
	box.add_child(_contact)
	_shot = CheckBox.new()
	_shot.text = T.t("Bildschirmfoto mitschicken – die Labor-Ansicht (klein)")
	_shot.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_shot.focus_mode = Control.FOCUS_NONE
	_shot.toggled.connect(func(_on): _paint_prev())
	_check_look(_shot)                                   # Besitzer 29.11.2026: clearly visible (frame, contrast)
	box.add_child(_shot)
	_prev = TextureRect.new()
	_prev.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_prev.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT
	_prev.custom_minimum_size = Vector2(0, 120)
	_prev.visible = false
	box.add_child(_prev)
	_status = _wrap(UI.small("", UI.TXT))
	_status.visible = false
	box.add_child(_status)
	var bt := HBoxContainer.new()
	bt.alignment = BoxContainer.ALIGNMENT_END
	bt.add_theme_constant_override("separation", 8)
	var cancel := Button.new()
	cancel.text = T.t("Abbrechen")
	cancel.custom_minimum_size = Vector2(0, 36)
	cancel.pressed.connect(close)
	bt.add_child(cancel)
	_send_b = Button.new()
	_send_b.text = T.t("Senden")
	_send_b.custom_minimum_size = Vector2(96, 36)
	UI.primary(_send_b)
	_send_b.pressed.connect(send)
	bt.add_child(_send_b)
	box.add_child(bt)
	_http = HTTPRequest.new()
	_http.timeout = 25.0
	_http.request_completed.connect(_done)
	add_child(_http)
	set_kind("idea")
	set_stars(0)


static func check_tex(on: bool, alpha := 1.0) -> ImageTexture:
	"""a drawn check box 22 × 22: light frame on a dark field, checked = blue with a white tick (the theme draws none)"""
	var n := 22
	var im := Image.create(n, n, false, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0))
	var frame := (UI.ACC if on else Color("#c8d3e0"))
	var fill := (UI.ACC if on else UI.FIELD)
	for y in range(1, n - 1):
		for x in range(1, n - 1):
			var edge := x < 3 or y < 3 or x > n - 4 or y > n - 4
			var corner := (x < 3 or x > n - 4) and (y < 3 or y > n - 4)
			if corner and (x == 1 or x == n - 2) and (y == 1 or y == n - 2):
				continue                                 # slightly round corners
			var c: Color = frame if edge else fill
			c.a *= alpha
			im.set_pixel(x, y, c)
	if on:
		var pts := [Vector2(5.5, 11.5), Vector2(9.5, 15.5), Vector2(16.5, 6.5)]
		for i in range(2):
			var a: Vector2 = pts[i]
			var b: Vector2 = pts[i + 1]
			for k in range(40):
				var p := a.lerp(b, k / 39.0)
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						var q := Vector2i(int(round(p.x)) + dx, int(round(p.y)) + dy)
						if q.x >= 0 and q.y >= 0 and q.x < n and q.y < n and absi(dx) + absi(dy) < 2:
							im.set_pixel(q.x, q.y, Color(1, 1, 1, alpha))
	return ImageTexture.create_from_image(im)


func _check_look(cb: CheckBox) -> void:
	"""the check box of «Bildschirmfoto» with a framed row and a box that stands out on the dark panel"""
	cb.add_theme_icon_override("checked", check_tex(true))
	cb.add_theme_icon_override("unchecked", check_tex(false))
	cb.add_theme_icon_override("checked_disabled", check_tex(true, 0.45))
	cb.add_theme_icon_override("unchecked_disabled", check_tex(false, 0.45))
	cb.add_theme_constant_override("h_separation", 10)
	var st := UI.box(UI.FIELD, UI.MUT.darkened(0.25), 8, 8, 1)
	for s_ in ["normal", "pressed", "focus", "disabled"]:
		cb.add_theme_stylebox_override(s_, st)
	var hv := UI.box(UI.FIELD, UI.ACC, 8, 8, 1)
	for s_ in ["hover", "hover_pressed"]:
		cb.add_theme_stylebox_override(s_, hv)


func _wrap(l: Label) -> Label:
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


func set_kind(k: String) -> void:
	_kind = k if KINDS.any(func(x): return x[0] == k) else "idea"
	for kk in _kind_btns:
		if kk == "_grid":
			continue
		var b: Button = _kind_btns[kk]
		var on: bool = kk == _kind
		var st := UI.box(UI.ORG.darkened(0.72) if on else UI.BTN2, UI.ORG if on else UI.LINE, 10, 8, 1)
		for s in ["normal", "hover", "pressed", "focus"]:
			b.add_theme_stylebox_override(s, st)


func set_stars(i: int) -> void:
	_stars = clampi(i, 0, 5)
	for j in range(_star_ics.size()):
		var ic: Control = _star_ics[j]
		ic.set_meta("on", j < _stars)
		ic.queue_redraw()


func adresse() -> String:
	"""where MoveEye at the host takes the message: the origin of this page + PATH; "" = unknown (not in a browser)"""
	if test_url != "":
		return test_url
	if not OS.has_feature("web"):
		return ""
	var o = JavaScriptBridge.eval("location.origin", true)
	if typeof(o) != TYPE_STRING or not (str(o).begins_with("https://") or str(o).begins_with("http://")):
		return ""
	return str(o) + PATH


func ansicht() -> Image:
	"""the lab view as it is now (without the panel): the picture of its SubViewport, else the window cut to the 3D area"""
	if labor == null:
		return null
	var im: Image = labor.vp.get_texture().get_image() if labor.vp != null and labor.vp.get_texture() != null else null
	if im != null and im.get_width() >= 64 and im.get_height() >= 64:
		return im
	var whole := get_viewport().get_texture().get_image()
	if whole == null or whole.is_empty():
		return null
	var area = labor._w.get("area")
	if area is Control and (area as Control).is_visible_in_tree():
		var r := Rect2i((area as Control).get_global_rect()).intersection(Rect2i(Vector2i.ZERO, whole.get_size()))
		if r.size.x >= 64 and r.size.y >= 64:
			return whole.get_region(r)
	return whole


func open() -> void:
	if visible:
		get_parent().move_child(self, -1)
		return
	_img = ansicht()
	_prev.texture = null
	_status.visible = false
	_send_b.disabled = false
	visible = true
	get_parent().move_child(self, -1)
	_paint_prev()
	_place()
	if not (labor != null and labor.touch):
		_text.grab_focus()


func close() -> void:
	visible = false


func _paint_prev() -> void:
	_prev.visible = _shot.button_pressed and _img != null
	if _prev.visible and _prev.texture == null:
		var sm: Image = _img.duplicate()
		sm.resize(320, max(1, int(320.0 * sm.get_height() / max(1, sm.get_width()))), Image.INTERPOLATE_BILINEAR)
		_prev.texture = ImageTexture.create_from_image(sm)
	if visible:
		_place()


func _place() -> void:
	"""in the middle, at most 520 px wide (on a phone the whole width less a margin)"""
	await get_tree().process_frame
	var vs := get_viewport_rect().size
	var w := minf(520.0, vs.x - 16.0)
	(_kind_btns["_grid"] as GridContainer).columns = 4 if w >= 440.0 else 2
	custom_minimum_size = Vector2(w, 0)
	reset_size()
	await get_tree().process_frame
	reset_size()
	position = ((vs - size) / 2.0).max(Vector2(8, 8))


static func shot_jpg(img: Image) -> PackedByteArray:
	"""the lab view as a small JPEG: at most SHOT_W wide and SHOT_MAX bytes"""
	if img == null or img.is_empty():
		return PackedByteArray()
	var im: Image = img.duplicate()
	if im.get_format() != Image.FORMAT_RGB8:
		im.convert(Image.FORMAT_RGB8)
	if im.get_width() > SHOT_W:
		im.resize(SHOT_W, max(1, int(im.get_height() * float(SHOT_W) / im.get_width())), Image.INTERPOLATE_BILINEAR)
	for q in [0.7, 0.55, 0.4]:
		var b := im.save_jpg_to_buffer(q)
		if not b.is_empty() and b.size() <= SHOT_MAX:
			return b
	return PackedByteArray()


func payload() -> Dictionary:
	var d := {"kind": _kind, "stars": _stars, "text": _text.text.strip_edges().left(TEXT_MAX),
			"contact": _contact.text.strip_edges().left(120), "lang": T.lang(), "page": "Roboter-Labor"}
	if labor != null:
		d["modell"] = str(labor.variante)
		d["sim"] = str(labor.sim_version())
	if _shot.button_pressed and _img != null:
		var j := shot_jpg(_img)
		if not j.is_empty():
			d["shot"] = Marshalls.raw_to_base64(j)
	return d


func _say(code: String) -> void:
	_status.text = T.t(MELDUNG.get(code, MELDUNG["weg"]))
	_status.add_theme_color_override("font_color", UI.GRN if code == "ok" else UI.RED)
	_status.visible = true
	_place()


func send() -> void:
	if busy:
		return
	if _text.text.strip_edges().length() < 3:
		last = {"code": "short", "status": 0}
		_say("short")
		return
	if _text.text.strip_edges().length() > TEXT_MAX:
		last = {"code": "big", "status": 0}
		_say("big")
		return
	var url := adresse()
	if url == "":
		last = {"code": "weg", "status": 0}
		_say("weg")
		return
	var d := payload()
	last = {"url": url, "body": d, "code": "", "status": 0}
	busy = true
	_send_b.disabled = true
	_status.text = T.t("Wird gesendet …")
	_status.add_theme_color_override("font_color", UI.MUT)
	_status.visible = true
	var err := _http.request(url, PackedStringArray(["Content-Type: application/json"]), HTTPClient.METHOD_POST, JSON.stringify(d))
	if err != OK:
		_done(HTTPRequest.RESULT_CANT_CONNECT, 0, PackedStringArray(), PackedByteArray())


func _done(result: int, status: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	busy = false
	_send_b.disabled = false
	var code := "weg"
	if result == HTTPRequest.RESULT_SUCCESS:
		var j = JSON.parse_string(body.get_string_from_utf8())
		if typeof(j) == TYPE_DICTIONARY and str(j.get("code", "")) in MELDUNG:
			code = str(j["code"])
		elif status == 429:
			code = "rate"
		elif status == 413:
			code = "big"
	if code in ["origin", "bad"]:
		code = "weg"
	last["code"] = code
	last["status"] = status
	_say(code)
	if code == "ok":
		_text.text = ""
		_shot.button_pressed = false
		set_stars(0)
		get_tree().create_timer(2.5).timeout.connect(func(): if last.get("code") == "ok" and not busy: close())


func fill(d: Dictionary) -> void:
	"""tests: fill the fields"""
	set_kind(str(d.get("kind", "idea")))
	set_stars(int(d.get("stars", 0)))
	_text.text = str(d.get("text", ""))
	_contact.text = str(d.get("contact", ""))
	_shot.button_pressed = bool(d.get("shot", false))


func _unhandled_key_input(e: InputEvent) -> void:
	if visible and e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE:
		close()
		get_viewport().set_input_as_handled()
