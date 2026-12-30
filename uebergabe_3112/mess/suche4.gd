extends SceneTree
# -- seed sekunden
var ZT := 1.0
var main; var lab; var a
const G := {"DUCK_X":[-0.14,0.06],"SCHRAEG":[0.35,0.9],"NICK":[-0.3,0.4],"KP":[0.0,2.0],"KD":[0.0,0.2],"STOSS":[1.6,3.0],"KRAFT":[1.0,2.0],"VORN":[-0.0,0.16],"HINTEN":[0.0,0.16],"DUCK_H":[0.13,0.24],"LANDE_H":[0.28,0.42],"FEDER_H":[0.15,0.27],"FEDER_T":[0.12,0.4],"VORAUS":[0.0,0.25]}
func _initialize():
	a = OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120*ZT): await physics_frame
func wert(p: Dictionary, vor := 1.0) -> Array:
	for k in p: lab.bew.sprung.set(k, p[k])
	lab.stop_all(); lab.model.root_xf = lab.starts["start"]; lab.reset(); await warte(0.8)
	lab.manual = Vector3(0, vor, 0); lab.bew.cmd = lab.manual
	var u0 = lab.bew.umgefallen
	lab.bew.springen()
	var mu := 1.0; var t := 0
	while lab.bew.mode == "sprung" and t < 480*ZT:
		await physics_frame; t += 1; mu = minf(mu, lab.model.body_xf().basis.y.y)
	lab.manual = Vector3.ZERO
	await warte(0.3)
	var s = lab.bew.sprung
	var gut = lab.bew.umgefallen == u0 and mu > 0.7
	return [s.weit + 1.5*s.hoch - maxf(0.0, 0.95-mu) if gut else -1.0 + mu, s.weit, s.hoch, mu]
func sicher(p: Dictionary, rng, ab: float) -> Array:
	"""the worst of 6 jumps with small disturbances"""
	var best := [9.0]
	for k in 6:
		var q := p.duplicate()
		for x in ["KRAFT","DUCK_H","NICK","SCHRAEG","FEDER_T"]: q[x] *= 1.0 + (rng.randfn(0.0, 0.01) if k > 0 else 0.0)
		var w: Array = await wert(q)
		if w[0] < best[0]: best = w
		if best[0] <= ab: break
	return best
func _l():
	for i in 20: await process_frame
	lab = load("res://scripts/roboter_labor.gd").new(); lab.main = main; lab.mehr = main.mehr; root.add_child(lab)
	lab.open(); lab.set_variante("kp"); lab.set_groesse(float(a[2])); ZT = sqrt(float(a[2])); lab.set_power(true); await warte(0.3)
	var rng := RandomNumberGenerator.new(); rng.seed = int(a[0])
	var best := {"DUCK_X": 0.052, "SCHRAEG": 0.9, "NICK": 0.302, "KP": 0.711, "KD": 0.0, "STOSS": 3.0, "KRAFT": 1.05, "VORN": 0.018, "HINTEN": 0.0, "DUCK_H": 0.141, "LANDE_H": 0.333, "FEDER_H": 0.27, "FEDER_T": 0.163, "VORAUS": 0.005}
	var bw: Array = await sicher(best, rng, -9.0)
	var t0 := Time.get_ticks_msec(); var n := 0; var sig := 0.25
	while Time.get_ticks_msec() - t0 < int(a[1])*1000:
		var p := best.duplicate()
		var breit := rng.randf() < 0.1
		for k in G:
			if breit: p[k] = rng.randf_range(G[k][0], G[k][1])
			elif rng.randf() < 0.5: p[k] = clampf(p[k] + rng.randfn(0.0, sig)*(G[k][1]-G[k][0]), G[k][0], G[k][1])
		var w: Array = await sicher(p, rng, bw[0]); n += 1
		if w[0] > bw[0]:
			if w[0] > bw[0]:
				bw = w; best = p; sig = 0.2
				var o := ""
				for k in p: o += "%s=%.3f," % [k, p[k]]
				print("SPRUNG n%d %s | %s" % [n, str(w), o])
		else: sig = maxf(0.06, sig*0.99)
	print("SPRUNG fertig n%d %s" % [n, str(bw)])
	quit()
