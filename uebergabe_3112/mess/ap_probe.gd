extends SceneTree
# Auto-Power aus: meldet es auf den alten Strecken irgendwo ein Hindernis? (soll: nur, was der Roboter nicht schafft)
class P extends "res://scripts/roboter_autopower.gd":
	var hier := Transform3D()
	func bezug(): return hier
var main; var lab
func _initialize():
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func _l():
	for i in 20: await process_frame
	lab = main.roboter; lab.open()
	for v in ["8","6","4","3","2","k4","k6","kp","q4","mover","wagen"]:
		lab.set_variante(v)
		for i in 5: await physics_frame
		var p = P.new(); p.lab = lab; p._w = p.MASSE.new(lab.model); p._g = 1.0
		var funde := {}
		for k in lab.starts:
			if str(k).begins_with("ap_") or (lab.fahrzeug() != str(k).begins_with("fz_")) or k in ["fz_hang_quer"]: continue
			var s: Transform3D = lab.starts[k]
			var alt := 0.0
			for n in 30 if not lab.fahrzeug() else 190:
				var o = s.origin + Vector3(n*0.1, 0, 0)
				var g: float = p._treffer(o, alt, 0.12)[0]
				if g > -50: alt = g
				p.hier = Transform3D(Basis(), Vector3(o.x, alt + 0.3, o.z))
				var h = p.voraus(Vector3.RIGHT, p._weite())
				if not h.is_empty() and not funde.has(k): funde[k] = "%s x %.2f+%.2f h %.2f b %.2f" % [h["art"], o.x, h["abstand"], h["hoehe"], h["breite"]]
		print("PROBE ", v, " ", funde)
	quit()
