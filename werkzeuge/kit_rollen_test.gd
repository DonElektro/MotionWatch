extends SceneTree
## Test «Die eigene Spielfigur passt zur Rolle» (Besitzer 22.12.2026), ohne Bild, mit der echten Welt (main.tscn):
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_rollen_test.gd" -- --no-update --no-tour
## Fehler: in «Die Karte des Grossvaters» waren Geschlecht, Haare, Haarfarbe und Haut der eigenen Figur Zufall, eine
## «Tochter» konnte als Mann mit weissen Haaren erscheinen. Jetzt stehen sie in kit_figur.gd LOOKS («rolle»).
##   1. Alle vier Rollen, je 12 Neubauten (kit_figur.bauen) mit verschiedenen Zufalls-Startwerten und wechselndem Wetter:
##      Geschlecht, Körper, Frisur, Haarfarbe, Haut, Grösse immer gleich und passend; Jacke, Cap, Rucksack wie bisher –
##      als MakeHuman-Figur in Lite und «schön», ohne Menschen-Paket (Quaternius-Figur und einfache Formen)
##   2. Nachgeladenes Menschen-Paket (_schoen_neu): dieselbe Person
##   3. Gegenprobe: ohne «rolle» im Aussehen (wie früher) ist es Zufall – der Test würde es merken
##   4. Die Kapitel 1–7 wirklich gestartet (Rollen abwechselnd): die Figur im Spiel ist die der Rolle
## Ende: «Kit-Rollen-Test OK» oder «SCRIPT ERROR: Kit-Rollen-Test: …» (Exit-Code 0 / 1).

const KF = preload("res://scripts/kit_figur.gd")
const FM = preload("res://scripts/figur_mensch.gd")
const FP = preload("res://scripts/figur_paket.gd")
const FPf = preload("res://scripts/figur_pflicht.gd")
const Figur = preload("res://scripts/figur.gd")
const Quality = preload("res://scripts/quality.gd")
const N := 12
const SOLL := {"enkelin": ["f", "lang"], "enkel": ["m", "kurz"], "tochter": ["f", "lang"], "sohn": ["m", "kurz"]}


class Buehne extends Node3D:                                # what kit_figur.gd needs to build the figure
	var main
	var par = null
	var halt = null
	var uhr := 0.0


var main
var errs := []
var n_ok := 0


func ok(what: String, cond: bool) -> void:
	if cond:
		n_ok += 1
		print("  ok ", what)
	else:
		errs.append(what)
		print("  FEHLER ", what)


func _initialize() -> void:
	main = load("res://main.tscn").instantiate()
	root.add_child(main)
	current_scene = main
	_run.call_deferred()


func wait(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func _wer(a) -> Dictionary:
	"""who the figure is, as built"""
	var d := {"sex": a.sex, "masse": (a.body_root.scale as Vector3).snapped(Vector3.ONE * 0.0001)}
	if a.fig is FM:
		d["art"] = "mensch"
		d["koerper"] = a.fig.body_key
		d["frisur"] = a.fig.hair_key
		d["haut"] = (a.fig._p["skin"] as Color).to_html(false)
		d["haar"] = (a.fig._hair_c as Color).to_html(false)
	elif a.fig is FP:
		d["art"] = "paket"
		d["koerper"] = a.fig.sex
		d["frisur"] = _paket_frisur(a.fig)
		d["haar"] = (a.fig._hair_c as Color).to_html(false)
	else:
		d["art"] = "formen"
		d["farben"] = _kopf_farben(a)
	return d


func _paket_frisur(f) -> String:
	var out := []
	for c in f.skel.get_children():
		if c is MeshInstance3D and c.has_meta("hair"):
			out.append("%d" % (c as MeshInstance3D).mesh.surface_get_array_len(0))
	out.sort()
	return ",".join(out)


func _kopf_farben(a) -> String:
	"""shapes: number of parts of the head in each colour (skin, hair, long hair = more parts)"""
	var n := {}
	for c in a.head.get_children():
		if c is MeshInstance3D and ((c as MeshInstance3D).layers & 1) != 0:
			var mt = (c as MeshInstance3D).material_override
			if mt is BaseMaterial3D:
				var h: String = (mt as BaseMaterial3D).albedo_color.to_html(false)
				n[h] = int(n.get(h, 0)) + 1
	var k := n.keys()
	k.sort()
	return ",".join(k.map(func(x): return "%s×%d" % [x, n[x]]))


func _natuerlich(hex: String) -> bool:
	var c := Color.html(hex)
	return c.s > 0.3 and c.v < 0.7                          # neither grey nor white


func _passt(rolle: String, d: Dictionary) -> bool:
	var ro: Dictionary = KF.LOOKS[rolle].get("rolle", {})
	if ro.is_empty() or str(d["sex"]) != str(SOLL[rolle][0]):
		return false
	if str(d["art"]) == "mensch":
		return str(d["koerper"]) == "%s_schlank" % SOLL[rolle][0] and str(d["frisur"]) == str(SOLL[rolle][1]) \
			and str(d["haar"]) == str(ro["haarfarbe"]) and _natuerlich(str(d["haar"])) and str(d["haut"]) == str(ro["haut"])
	if str(d["art"]) == "paket":
		return str(d["koerper"]) == str(SOLL[rolle][0]) and str(d["haar"]) == str(ro["haarfarbe"])
	return str(d["farben"]).contains(str(ro["haarfarbe"])) and str(d["farben"]).contains(str(ro["haut"]))


func _reihe(kf, rolle: String, name_: String, art: String) -> void:
	var gesehen := {}
	var falsch := 0
	var kleid := 0
	for i in range(N):
		main.weather = ["clear", "rain", "clear"][i % 3]    # clothes follow the weather - the person does not
		main.ambient = [18.0, 9.0, 25.0, 2.0][i % 4]
		seed(1000 + 77 * i)
		kf.bauen(rolle, Vector3(2, 0, -5), 0.0)
		var d := _wer(kf.a)
		gesehen[str(d)] = true
		if not _passt(rolle, d) or str(d["art"]) != art:
			falsch += 1
		var jc: Color = kf.a._jacket_c
		var js: Color = Figur.LOOK_COLS[str(KF.LOOKS[rolle]["col"])]                # (auf 1/255 genau: kit_aussehen.gd COL)
		if absf(jc.r - js.r) + absf(jc.g - js.g) + absf(jc.b - js.b) > 0.012 \
				or not bool(kf.a.look["pack"]) or (str(kf.a.look["hat"]) == "cap") != (rolle == "enkel"):
			kleid += 1
		await process_frame
	ok("%s, %s: immer dieselbe Person (%d verschiedene in %d Neubauten)" % [name_, rolle, gesehen.size(), N], gesehen.size() == 1)
	ok("%s, %s: passt zur Rolle (%d falsch) %s" % [name_, rolle, falsch, gesehen.keys()[0]], falsch == 0)
	ok("%s, %s: Jacke, Cap, Rucksack wie bisher" % [name_, rolle], kleid == 0)


func _run() -> void:
	await wait(2.0)
	main.eco_idle = false
	main.control({"action": "set", "id": "auto", "value": false})
	FPf.laden_mode = "aus"
	ok("Menschen-Paket im Repository da", FM.mpack_path() != "")
	_eigene()
	ok("vier Rollen", KF.LOOKS.keys().size() == 4 and SOLL.keys().all(func(r): return KF.LOOKS.has(r)))
	var b := Buehne.new()
	b.main = main
	main.add_child(b)
	var kf = KF.new(b)
	var wetter = main.weather
	var temp = main.ambient
	var lite0 := Quality.lite()
	var q0 = main.quality
	# ---- 1. every way the figure can be built ----
	for st in [["Lite", true, "simple", false, "mensch"], ["schön", false, "nice", false, "mensch"],
			["ohne Menschen-Paket", false, "nice", true, "paket"], ["ohne Paket, einfach", true, "simple", true, "formen"]]:
		Quality.set_lite(st[1])
		main.quality = st[2]
		FM.test_ohne = st[3]
		FM.mreset()
		for rolle in SOLL:
			await _reihe(kf, rolle, st[0], st[4])
	# ---- 2. the pack arrives later ----
	for rolle in SOLL:
		FM.test_ohne = true
		FM.mreset()
		kf.bauen(rolle, Vector3(2, 0, -5), 0.0)
		kf.zustand = "boden"
		var vor: String = _wer(kf.a)["art"]
		FM.test_ohne = false
		FM.mreset()
		kf._schoen_neu(kf.a, rolle)
		var d := _wer(kf.a)
		ok("Paket nachgeladen, %s: %s → %s, passt" % [rolle, vor, d["art"]], vor == "formen" and str(d["art"]) == "mensch" and _passt(rolle, d))
		await process_frame
	# ---- 3. the old way was chance ----
	var alt := {}
	for i in range(N):
		seed(1000 + 77 * i)
		var a = main.Actor.new()
		a.controlled = true
		a.look = KF.LOOKS["tochter"].duplicate()
		a.look.erase("rolle")
		main.add_child(a)
		a.setup(main, "person", Vector3(2, 0, -5), Vector3(4, 0, -5), 1.5)
		alt[str(_wer(a))] = true
		a.queue_free()
		await process_frame
	ok("Gegenprobe: ohne «rolle» Zufall (%d verschiedene)" % alt.size(), alt.size() > 1)
	kf.weg()
	b.queue_free()
	main.weather = wetter
	main.ambient = temp
	Quality.set_lite(lite0)
	main.quality = q0
	# ---- 4. the real chapters ----
	for kap in range(1, 8):
		var rolle: String = SOLL.keys()[kap % 4]
		main.control({"action": "kit", "do": "start", "kapitel": kap, "rolle": rolle, "name": "Test", "touch": false,
				"kette": false, "speichern": false})
		var t := 0.0
		while t < 90.0 and (main.kit == null or main.kit.figur == null or int(main.kit.kapitel) != kap or not main.kit.figur.ok()):
			await wait(0.2)
			t += 0.2
		var da: bool = main.kit != null and main.kit.figur != null and main.kit.figur.ok()
		ok("Kapitel %d als %s: die Figur ist die der Rolle" % [kap, rolle], da and _passt(rolle, _wer(main.kit.figur.a)))
		main.control({"action": "kit", "do": "stop"})
		await wait(0.5)
	FPf.laden_mode = ""
	print("Kit-Rollen-Test: %d ok, %d Fehler" % [n_ok, errs.size()])
	if errs.is_empty():
		print("Kit-Rollen-Test OK")
		quit(0)
	else:
		push_error("Kit-Rollen-Test: " + ", ".join(errs))
		print("SCRIPT ERROR: Kit-Rollen-Test: " + ", ".join(errs))
		quit(1)


func _eigene() -> void:
	"""«einmal gestalten, überall damit spielen» (Besitzer 23.12.2026, kit_aussehen.gd)"""
	const KA = preload("res://scripts/kit_aussehen.gd")
	var vorher: Dictionary = main.ex_figur
	main.ex_figur = {}
	ok("nichts gestaltet: Person der Rolle", not KA.eigene(main) and str(KA.held(main, "sohn", KF.LOOKS["sohn"])["figur"]["haarfarbe"]) == "2f2219")
	main.ex_figur = {"stufe": "einfach"}
	ok("nur die Darstellung gewählt: Person der Rolle, einfach", not KA.eigene(main) and str(KA.held(main, "sohn", KF.LOOKS["sohn"])["figur"]["stufe"]) == "einfach")
	main.ex_figur = {"sex": "m", "alter": "alt", "groesse": "l", "bau": "kraeftig", "haar": "kranz", "haarfarbe": "999999", "bart": true, "bart_form": "lang", "hut": "helm",
			"jacke": "2e8c4d", "oben": "weste", "stoecke": true, "rucksack": false}
	var so: Dictionary = KA.held(main, "sohn", KF.LOOKS["sohn"])["figur"]
	ok("Sohn: eigene Kleider, Hut, Bart, Bau; Alter und Grösse von der Rolle", so["oben"] == "weste" and so["hut"] == "helm" and so["bart"] and so["bau"] == "kraeftig" and so["alter"] == "erw"
			and so["groesse"] == "" and so["rucksack"] and not so["stoecke"] and so["haar"] == "kurz")
	var to: Dictionary = KA.held(main, "tochter", KF.LOOKS["tochter"])["figur"]
	ok("Tochter: Frau, ohne Bart, eigene Kleider", to["sex"] == "f" and not to["bart"] and to["haar"] == "lang" and to["jacke"] == "2e8c4d" and to["oben"] == "weste")
	# Enkel (14-16): nie ein Bart, graue Haare werden braun; die gespeicherte Figur und die anderen Rollen bleiben (3.129.0)
	var gespeichert: Dictionary = main.ex_figur.duplicate(true)
	var en: Dictionary = KA.held(main, "enkel", KF.LOOKS["enkel"])["figur"]
	ok("Enkel: ohne Bart, Haare braun statt grau, Kleider bleiben", not en["bart"] and en["haarfarbe"] == "73522e" and en["jacke"] == "2e8c4d" and en["hut"] == "helm")
	ok("Sohn: Bart und graue Haare bleiben", so["bart"] and so["haarfarbe"] == "999999" and to["haarfarbe"] == "999999")
	ok("gespeicherte Figur unverändert", main.ex_figur == gespeichert and main.ex_figur["bart"] and main.ex_figur["haarfarbe"] == "999999")
	main.ex_figur["haarfarbe"] = "bf9959"
	ok("Enkel: andere Haarfarben bleiben", KA.held(main, "enkel", KF.LOOKS["enkel"])["figur"]["haarfarbe"] == "bf9959")
	main.ex_figur = vorher
	# Personen der Geschichte: jede Person hat ihr festes Aussehen, die beiden Männer sind jung (Rückblenden)
	for x in [["lia", "f", "Haar_zopf", ""], ["gv", "m", "Hut_hut_Krone", "Bart_voll"], ["toni", "m", "Hut_muetze_Kuppel", "Bart_schnauz"]]:
		var Act = main.Actor
		Act.npc_look = {"schoen": true, "sex": x[1], "pack": true, "jacket": Color(0.5, 0.3, 0.2), "trousers": Color(0.2, 0.2, 0.3), "figur": KA.person(main, x[0])}
		var a = Act.new()
		main.add_child(a)
		a.setup(main, "person", Vector3(4, 0, -5), Vector3(4, 0, -6), 1.3)
		Act.npc_look = {}
		var nn: Array = a.fig.skel.get_children().map(func(m): return str(m.name)) if a.fig is FM else []
		ok("Person %s: neues Aussehen, jung, Rucksack" % x[0], a.fig is FM and a.fig.kopf_neu != null and a.fig.body_key == str(x[1]) + "_schlank" and str(x[2]) in nn
				and (str(x[3]) == "" or str(x[3]) in nn) and "Kleid_Sack_Sack" in nn)
		a.queue_free()
