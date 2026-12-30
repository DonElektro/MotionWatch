extends SceneTree
# Sprung auf / über etwas: -- Läufe Sätze (h=Höhe,t=Dicke,d=Abstand Mitte-Kante,g=Grösse, sonst Namen aus roboter_pro_sprung.gd); -- Seed
var main; var lab; var a
func _initialize():
	a = OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	for i in 20: await process_frame
	lab = main.roboter; lab.open(); lab.set_variante("kp"); await warte(0.3)
	var S0 := {}
	for satz in a.slice(1):
		var h := 0.35; var th := 3.0; var d := 0.46; var g := 1.0
		var S = lab.bew.sprung
		for k in S0: S.set(k, S0[k])
		for x in satz.split(","):
			var k = x.split("=")
			match k[0]:
				"g": g = float(k[1])
				"h": h = float(k[1])
				"t": th = float(k[1])
				"d": d = float(k[1])
				_:
					if not S0.has(k[0]): S0[k[0]] = S.get(k[0])
					S.set(k[0], float(k[1]))
		if lab.groesse != g: lab.set_groesse(g)
		lab.set_power(true)
		var kx: float = lab.starts["start"].origin.x + 0.6*g
		var sb := StaticBody3D.new(); sb.collision_layer = 1; sb.collision_mask = 0
		var pm := PhysicsMaterial.new(); pm.friction = 1.0; sb.physics_material_override = pm
		var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(th, h, 1.6)*g; cs.shape = bx; sb.add_child(cs)
		lab.world.add_child(sb); sb.global_position = Vector3(kx + th*g*0.5, h*g*0.5, 0)
		var rng := RandomNumberGenerator.new(); rng.seed = 3
		var gut := 0; var z := []
		var K = S.KRAFT; var N = S.NICK; var D = S.DUCK_H
		for l in int(a[0]):
			var e := 0.012 if l > 0 else 0.0
			S.KRAFT = K*(1+rng.randfn(0,e)); S.NICK = N*(1+rng.randfn(0,e)); S.DUCK_H = D*(1+rng.randfn(0,e))
			var dd := d + (rng.randf_range(-0.03,0.03) if l > 0 else 0.0)
			lab.stop_all(); lab.model.root_xf = Transform3D(Basis(Vector3.UP, rng.randf_range(-0.04,0.04) if l > 0 else 0.0), Vector3(kx - dd*g, 0, 0)); lab.reset(); await warte(0.9*sqrt(g))
			lab.bew.cmd = Vector3(0,1,0); lab.manual = Vector3(0,1,0)
			var u0 = lab.bew.umgefallen; lab.bew.springen()
			var mu := 1.0; var t := 0; var ym := 0.0
			while lab.bew.mode == "sprung" and t < 600*sqrt(g):
				await physics_frame; t += 1; mu = minf(mu, lab.model.body_xf().basis.y.y); ym = maxf(ym, lab.model.body_xf().origin.y/g)
			lab.manual = Vector3.ZERO; lab.bew.stop(); await warte(0.5*sqrt(g))
			var o = lab.model.body_xf(); var dr = (o.origin.x - kx)/g
			var ok2: bool = lab.bew.umgefallen == u0 and o.basis.y.y > 0.95 and lab.bew.lage > 0
			if th > 1.0: ok2 = ok2 and dr > 0.0 and o.origin.y/g > h + 0.3
			else: ok2 = ok2 and dr > th + 0.05
			gut += 1 if ok2 else 0
			if not ok2 or mu < 0.3:
				if OS.get_environment("AB") != "": z.append("ab"); break
			z.append("%s%.2f/%.2f/%.2f" % ["" if ok2 else "!", mu, dr, ym])
		S.KRAFT = K; S.NICK = N; S.DUCK_H = D
		sb.queue_free(); await physics_frame
		print("JP %s gut %d/%s | %s" % [satz, gut, a[0], " ".join(z)])
	quit()
