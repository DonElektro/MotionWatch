extends SceneTree
## CPU-Anzeige (Besitzer 22.12.2026): Text der Titelzeile, im Vollbild beim Logo, kein Reiter «CPU» mehr.
##   cd simulator3d && <godot> --headless --path . -s "$PWD/../werkzeuge/cpu_titel_test.gd" -- --no-update --no-tour
## Ende: «CPU-Titel-Test OK» oder «SCRIPT ERROR: CPU-Titel-Test: …».

var errs := []


func eq(n: String, a, b) -> void:
	if a != b:
		errs.append("%s: %s statt %s" % [n, str(a), str(b)])


func _init() -> void:
	call_deferred("lauf")


func lauf() -> void:
	var M = load("res://scripts/main.gd")
	eq("normal", M.cpu_text_von(11.2, 9.6), "PC 11 % · Sim 10 %")
	eq("voll", M.cpu_text_von(91.0, 60.0), "⚠ PC 91 % · Sim 60 %")
	eq("85 noch ohne Warnung", M.cpu_text_von(85.0, 60.0), "PC 85 % · Sim 60 %")
	eq("nur Sim", M.cpu_text_von(-1.0, 7.0), "PC – · Sim 7 %")
	eq("nichts gemessen", M.cpu_text_von(-1.0, -1.0), "")
	var F = load("res://scripts/fenster.gd")
	eq("Reiter", F.GROUP, ["map", "compass", "smalltv"])
	eq("Reiter-Namen", F.TAB_NAME.has("cpu"), false)
	var m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in 40:
		await process_frame
	m.mini_box.own = {"pc": 11.0, "sim": 10.0}
	m._titel_neu()
	eq("Titelzeile", m._titel_text.ends_with(" · PC 11 % · Sim 10 %") and m._titel_text.begins_with(m._titel_basis) and m._titel_basis != "", true)
	eq("beim Logo im Bedienfeld", m.ui_root.is_ancestor_of(m.cpu_pill), true)
	m.cpu_zeigen(false, "PC 11 % · Sim 10 %", 11.0)
	eq("im Fenster nicht beim Logo", m.cpu_pill.visible, false)
	m.cpu_zeigen(true, "PC 11 % · Sim 10 %", 11.0)
	eq("im Vollbild beim Logo", m.cpu_pill.visible and m.cpu_pill.text == "PC 11 % · Sim 10 %", true)
	m.cpu_zeigen(true, "", -1.0)
	eq("nichts gemessen: weg", m.cpu_pill.visible, false)
	eq("kein Fenster «cpu»", m.fenster != null and m.fenster.wins.has("cpu"), false)
	if errs.is_empty():
		print("CPU-Titel-Test OK")
	for e in errs:
		print("SCRIPT ERROR: CPU-Titel-Test: " + e)
	quit(0 if errs.is_empty() else 1)
