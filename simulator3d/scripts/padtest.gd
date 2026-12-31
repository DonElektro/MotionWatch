extends Control
## 3D-3.97: «Controller testen» - both sticks as circles: grey dot = what the stick sends, ring = rest position + dead zone,
## green dot = what the simulator uses after the drift is taken off. A drifting stick shows a grey dot off the middle while
## the green dot stays in the middle. Nr. sim-71: in the middle of the window, with every key (it lights up while it is pressed) and an ×.

const T := preload("res://scripts/i18n.gd")
const TASTEN := [["l2", "L2"], ["l1", "L1"], ["select", "Select"], ["start", "Menu"], ["r1", "R1"], ["r2", "R2"],
		["x", "X"], ["y", "Y"], ["a", "A"], ["b", "B"], ["l3", "L3"], ["r3", "R3"],
		["left", "✚ ←"], ["up", "✚ ↑"], ["down", "✚ ↓"], ["right", "✚ →"]]
const GROSS := Vector2(400, 372)

var main
var an := {}                          # the keys that are pressed right now (tests)


func _ready() -> void:
	custom_minimum_size = GROSS
	mouse_filter = Control.MOUSE_FILTER_STOP
	visible = false
	var x := Button.new()
	x.name = "zu"
	x.text = "✕"
	x.tooltip_text = T.t("Schliessen (Esc)")
	x.focus_mode = Control.FOCUS_NONE
	x.size = Vector2(40, 40)
	x.position = Vector2(GROSS.x - 44, 4)
	x.pressed.connect(func(): visible = false)
	add_child(x)
	_mitte()


func _mitte() -> void:
	"""whole window visible, also on a narrow phone"""
	var vs := get_viewport_rect().size
	var k := minf(1.0, minf((vs.x - 12.0) / GROSS.x, (vs.y - 12.0) / GROSS.y))
	size = GROSS
	scale = Vector2(k, k)
	position = ((vs - GROSS * k) / 2.0).round()


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.pressed:
		visible = false


func _process(_dt: float) -> void:
	if visible:
		_mitte()
		an = {}
		for t in TASTEN:
			if main.padmap != null and main.padmap.devices().any(func(d): return main.padmap.raw_btn(t[0], d)):
				an[t[0]] = true
		queue_redraw()


func _draw() -> void:
	var ex = main.explore
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.05, 0.07, 0.09, 0.95))
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.3, 0.6, 1.0, 0.9), false, 1.5)
	var f := get_theme_default_font()
	draw_string(f, Vector2(12, 28), T.t("Controller-Test"), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0.9, 0.93, 0.97))
	for st in range(2):
		var c := Vector2(110 + st * 180, 122)
		var R := 66.0
		draw_arc(c, R, 0, TAU, 48, Color(0.5, 0.55, 0.6), 1.5)
		var cen := Vector2(float(main.pad_center[st * 2]), float(main.pad_center[st * 2 + 1]))
		draw_arc(c + cen * R, float(main.pad_dead) * R, 0, TAU, 32, Color(1.0, 0.65, 0.2, 0.9), 1.5)
		var raw: Vector2 = ex.stick_raw(st)
		var cl: Vector2 = ex.stick(st)
		draw_circle(c + raw * R, 6.0, Color(0.6, 0.6, 0.65))
		draw_circle(c + cl * R, 5.0, Color(0.3, 0.95, 0.45))
		draw_string(f, c + Vector2(-60, R + 20), (T.t("links") if st == 0 else T.t("rechts")) + "  %.2f / %.2f" % [raw.x, raw.y], HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.75, 0.8, 0.85))
	for i in range(TASTEN.size()):
		var r := Rect2(12 + (i % 6) * 63.5, 226 + (i / 6) * 36, 58, 30)
		if i >= 12:
			r.position.x += 63.5
		var hell: bool = an.has(TASTEN[i][0])
		draw_rect(r, Color(0.2, 0.75, 0.4) if hell else Color(0.14, 0.17, 0.21))
		draw_rect(r, Color(0.4, 0.45, 0.5), false, 1.0)
		draw_string(f, r.position + Vector2(0, 20), TASTEN[i][1], HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 13, Color(0.03, 0.08, 0.04) if hell else Color(0.85, 0.88, 0.92))
	draw_string(f, Vector2(12, size.y - 12), T.t("grau = roh · grün = nach Drift-Korrektur · Ring = Totzone") + " %d %%" % int(float(main.pad_dead) * 100), HORIZONTAL_ALIGNMENT_LEFT, size.x - 24, 12, Color(0.75, 0.8, 0.85))
