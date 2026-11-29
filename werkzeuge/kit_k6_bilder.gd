extends SceneTree
## Bilder der Schlüsselmomente von Kapitel 6 «Das versteckte Tal» (Spiel, H6S) – mit Bild (Xvfb):
##   cd simulator3d && HOME=<test-home> xvfb-run -a -s "-screen 0 1280x720x24" <godot> --path . --resolution 1280x720 \
##     -s "$PWD/../werkzeuge/kit_k6_bilder.gd" -- --no-update --no-tour --aus /tmp/k6s_ [--nur s07] [--touch]
## Handy hoch: --resolution 780x1688 und --touch. Schreibt <aus><moment>.png und meldet «BILD <datei>».

var m = null
var k = null
var aus := "/tmp/k6s_"
var nur := ""
var touch := false

# moment -> [scene, seconds into its first film (-1 = skip the films, play), what to do before]
const MOMENTE := [
	["01_kluft_lia", "s01_kluft", 12.0, ""],
	["02_risse_waerme", "s02_risse", -1.0, "waerme"],
	["03_maggie_gang", "s03_maggie", -1.0, "hund"],
	["04_tagebuch1", "s03_maggie", -1.0, "tagebuch1"],
	["05_nebel_absatz", "s05_nebel", 3.0, ""],
	["06_gabelung", "s06_gabelung", -1.0, ""],
	["07_erster_blick", "s07_kanzel", 8.0, ""],
	["08_steinbock_kanzel", "s07_kanzel", 13.0, ""],
	["09_hohe_stufe", "s08_stufen", -1.0, "stufe"],
	["10_urwald_arve", "s10_urwald", -1.0, "arve"],
	["11_spalt_brett", "s12_spalt", 5.0, ""],
	["12_steg_tragen", "s13_steg", -1.0, "tragen"],
	["13_helle_steine", "s14_gumpe", -1.0, "steine"],
	["14_vorhang_waerme", "s16_vorhang", -1.0, "vorhang"],
	["15_skizze", "s17_wiese", -1.0, "skizze"],
	["16_rueckblende", "s18_rastplatz", -1.0, "rueckblende"],
	["17_zeichen", "s20_zeichen", 8.0, "zeichen"],
	["18_abschied", "s20_zeichen", 29.0, "zeichen"],
]


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	for i in range(a.size()):
		if a[i] == "--aus" and i + 1 < a.size():
			aus = a[i + 1]
		elif a[i] == "--nur" and i + 1 < a.size():
			nur = a[i + 1]
		elif a[i] == "--touch":
			touch = true
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func c(d: Dictionary) -> Dictionary:
	d["action"] = "kit"
	return m.control(d)


func _bis(cond: Callable, secs: float) -> bool:
	var t := 0.0
	while t < secs:
		if cond.call():
			return true
		await _warte(0.1)
		t += 0.1
	return cond.call()


func bild(name: String) -> void:
	await process_frame
	await process_frame
	var img := root.get_viewport().get_texture().get_image()
	var p := aus + name + ".png"
	img.save_png(p)
	print("BILD ", p)


func _lauf() -> void:
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	for mo in MOMENTE:
		if nur != "" and not str(mo[0]).contains(nur) and str(mo[1]) != nur:
			continue
		c({"do": "start", "kapitel": 6, "rolle": "tochter", "name": "Nina", "touch": touch, "kette": false, "szene": str(mo[1])})
		await _bis(func(): return m.kit != null and m.kit.running and m.kit.phase in ["film", "spiel"], 90.0)
		k = m.kit
		await _warte(1.0)
		var t_film := float(mo[2])
		if t_film >= 0.0:
			await _bis(func(): return k.phase == "film", 4.0)
			await _warte(t_film)
		else:
			for i in range(6):
				if k.phase == "film":
					c({"do": "skip"})
				await _warte(0.5)
		await _vorher(str(mo[3]))
		await bild(str(mo[0]))
		c({"do": "stop"})
		await _warte(1.5)
	quit(0)


func _setzen(x: float, z: float, blick: float) -> void:
	c({"do": "setzen", "tal": [x, z], "blick": blick})
	await _warte(0.6)


func _vorher(w: String) -> void:
	match w:
		"waerme":
			c({"do": "k3", "was": "waerme", "an": true})
			await _setzen(-851.0, 489.7, PI * 0.5)
			await _warte(1.0)
		"hund":
			await _setzen(-855.0, 489.7, PI * 0.5)
			c({"do": "k3", "was": "hund", "an": true})
			for i in range(40):
				var hp: Vector3 = k.hund.welt()
				var z: Vector3 = k.par.W(k.par.G(-866.0, 490.6))
				var d := Vector3(z.x - hp.x, 0, z.z - hp.z).normalized()
				k.hund.steuern(Vector2(d.x, d.z), 0.1)
				await _warte(0.05)
			await _warte(0.8)
		"tagebuch1":
			k.fund("seite1")
			await _bis(func(): return k.phase == "film", 3.0)
			await _warte(5.0)
		"stufe":
			await _setzen(-1037.5, 423.6, 2.1)
			await _warte(1.0)
		"arve":
			await _setzen(-1172.4, 472.4, 0.9)
			c({"do": "eingabe", "mv": [0, 0], "aktion": true, "s": 0.15})
			await _warte(1.0)
		"tragen":
			k.k3._brett_legen(true)
			k.k3.tragen = true
			await _warte(1.0)
		"steine":
			await _warte(1.0)
		"vorhang":
			c({"do": "k3", "was": "waerme", "an": true})
			await _setzen(-1243.6, 615.0, 2.8)
			await _warte(1.0)
		"skizze":
			await _setzen(-1302.0, 690.0, PI - 0.35)
			k.funde["seite4"] = true
			k.k3._skizze_zeigen(true)
			k.regie.yaw = PI - 0.35 + PI
			await _warte(1.0)
		"rueckblende":
			k.fund("seite5")
			await _bis(func(): return k.phase == "film", 3.0)
			c({"do": "skip"})
			await _bis(func(): return k.phase == "film", 4.0)
			await _warte(6.0)
		"zeichen":
			pass
