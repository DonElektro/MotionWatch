extends SceneTree
# Auto-Power messen: -- Variante Grösse(n) Bahn(en) an(1/0) Läufe Sekunden   (ap_absatz, ap_mauer, ap_quer)
var main; var lab
func _initialize():
	var p := ProjectSettings.globalize_path("user://roboter_labor.json")
	if FileAccess.file_exists(p): DirAccess.remove_absolute(p)
	main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	var a = OS.get_cmdline_user_args()
	for i in 20: await process_frame
	lab = main.roboter; lab.open(); lab.set_variante(a[0]); await warte(0.3)
	var rng := RandomNumberGenerator.new(); rng.seed = 5
	for g in a[1].split(","):
		lab.set_groesse(float(g)); await warte(0.3)
		if OS.get_environment("APH") != "":      # Höhe von Absatz und Mauer senken (Stück versinkt im Boden)
			for n in lab.world.get_children():
				if n is StaticBody3D and str(n.name) in ["ap_absatz","ap_quer"]: n.position.y -= ((0.35 if str(n.name) == "ap_absatz" else 0.30) - float(OS.get_environment("APH")))*float(g)
		for b in a[2].split(","):
			for l in int(a[4]):
				lab.set_power(false); lab.set_autopower(a[3] == "1"); lab.stop_all(); lab.bew.neu() if lab.bew.has_method("neu") else null; lab.model.root_xf = lab.starts[b]; lab.apply_pose("stehen", true); lab.bew.tempo = 0.2; 
				var s := float(g)
				if l > 0:
					lab.model.root_xf.origin += Vector3(rng.randf_range(-0.1,0.1), 0, rng.randf_range(-0.2,0.2))*s
					lab.model.root_xf.basis = Basis(Vector3.UP, rng.randf_range(-0.12,0.12))
					lab.model.place(true)
				await warte(1.0*sqrt(s))
				if lab.fahrzeug(): lab.manual = Vector3(0,1,0)
				else: lab.start_gang("auto")
				var z := ""; var t := 0.0; var zm = lab.starts[b].origin.z; var qm := 0.0; var up := 1.0; var ym := -9.0; var pw := 0.0
				var tief = -1.0; var log := ""
				while t < float(a[5])*sqrt(s):
					await physics_frame; t += 1.0/120
					if a.size() > 6 and int(t*120) % 120 == 0: print("  %.0f fig %.2v wagen %.2v %s cmd %.2v v %.2f %s" % [t, lab.auto.bezug().origin, lab.auto._w.body_xf().origin, lab.auto.zustand, lab.bew.cmd, lab.model.get("fig_v"), str(lab.model.info_fz()).left(700) if int(t)==20 else ""])
					var n = lab.auto.zustand + ("/" + lab.auto.teil if lab.auto.teil != "" else "")
					var x = lab.auto.bezug()
					if n != z: log += " %.1fs:%s(%.2f)" % [t/sqrt(s), n, x.origin.x]; z = n
					qm = maxf(qm, absf(x.origin.z*s - zm)/s); up = minf(up, x.basis.y.y); ym = maxf(ym, x.origin.y); pw += (1.0/120 if lab.power else 0.0)
					if x.origin.x > float(OS.get_environment("XE") if OS.get_environment("XE") != "" else "5.0") or x.origin.y < -0.5 or lab.auto.zustand == "steht": break
				var xe = lab.auto.bezug()
				print("AP %s %sx %s L%d x %.2f y %.2f quer %.2f oben_min %.2f hmax %.2f umw %d pow %d(%.1fs) steht %d t %.1f |%s | %s" % [a[0], g, b, l, xe.origin.x, xe.origin.y, qm, up, ym, lab.auto.umwege, lab.auto.mit_power, pw, lab.auto.gescheitert, t/sqrt(s), log, str(lab.auto.hindernis)])
				lab.stop_all()
	quit()
