extends SceneTree
## Bilder der Welt von Kapitel 6 (H6W): jeder Abschnitt am Morgen, Mittag und Abend, dazu eine Übersicht – mit Bild (Xvfb):
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --resolution 1280x720 \
##     -s "$PWD/../werkzeuge/k6_welt_bilder.gd" -- --no-update --no-tour --aus /tmp/k6_ [--nur felsband] [--zeiten 8,12.5,19.3] [--lite]
## Schreibt <aus><abschnitt>_<zeit>.png und meldet «BILD <datei>».

const G = preload("res://scripts/kit_k6_gelaende.gd")

var m = null
var k = null
var w = null
var aus := "/tmp/k6_"
var nur := ""
var zeiten := [8.0, 12.5, 19.3]

# id -> [camera valley x, z, height above ground, look at x, z, height above ground]
const SICHTEN := {
	"spalt": [-899.0, 490.0, 1.8, -884.0, 495.0, 1.5],
	"felsband": [-1022.0, 436.0, 2.2, -1300.0, 700.0, 0.0],
	"felsband_weg": [-930.0, 470.0, 3.0, -1030.0, 425.0, 0.0],
	"urwald": [-1146.0, 422.0, 1.8, -1176.0, 470.0, 3.0],
	"schlucht": [-1202.0, 532.0, 1.7, -1210.6, 550.0, 6.0],
	"schlucht_fall2": [-1236.5, 606.0, 1.7, -1242.8, 620.0, 8.0],
	"alpwiese": [-1262.0, 662.0, 2.0, -1400.0, 860.0, 25.0],
	"talende": [-1380.0, 812.0, 2.0, -1404.0, 880.0, 12.0],
	"uebersicht": [-1060.0, 360.0, 140.0, -1330.0, 740.0, 0.0]}


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for i in range(a.size()):
		if a[i] == "--aus" and i + 1 < a.size():
			aus = a[i + 1]
		elif a[i] == "--nur" and i + 1 < a.size():
			nur = a[i + 1]
		elif a[i] == "--zeiten" and i + 1 < a.size():
			zeiten = []
			for z in a[i + 1].split(","):
				zeiten.append(float(z))
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	c({"do": "start", "rolle": "enkelin", "name": "Test", "figur_test": true})
	var t := 0.0
	while t < 60.0 and (m.kit == null or str(m.kit.phase) != "spiel"):
		await _warte(0.2)
		t += 0.2
	k = m.kit
	c({"do": "frei", "on": true})
	w = load("res://scripts/kit_k6_welt.gd").new()
	w.bauen(k.bt)
	k.hud.visible = false
	for id in SICHTEN:
		if nur != "" and not id.begins_with(nur):
			continue
		var s: Array = SICHTEN[id]
		var fx := float(s[0]) + (float(s[3]) - float(s[0])) * 0.06
		var fz := float(s[1]) + (float(s[4]) - float(s[1])) * 0.06
		k.figur.setzen(w.welt_von(fx, fz, 0.05))
		if k.hund != null:
			k.hund.setzen_welt(w.welt_von(fx + 1.0, fz + 0.8, 0.05))
		for z in zeiten:
			m.set_hour(float(z))
			w.nebel_auto = true
			w.nebel = 1.0 - smoothstep(8.33, 9.67, float(z))
			# heights over the floor of the gorge / passage (the course of the kit only knows bergtal.H)
			var hc: float = w.boden(float(s[0]), float(s[1])) - k.par.G(float(s[0]), float(s[1])).y + float(s[2])
			var hb: float = w.boden(float(s[3]), float(s[4])) - k.par.G(float(s[3]), float(s[4])).y + float(s[5])
			c({"do": "kamera", "art": "fix", "tal": [s[0], s[1]], "h": hc, "blick_tal": [s[3], s[4], hb], "d": 0.1})
			await _warte(2.5)
			for i in range(4):
				await process_frame
			var img := root.get_viewport().get_texture().get_image()
			var f := "%s%s_%s.png" % [aus, id, str(z).replace(".", "_")]
			img.save_png(f)
			print("BILD ", f)
	w.aufraeumen()
	quit(0)
