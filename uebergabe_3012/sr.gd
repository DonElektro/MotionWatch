extends SceneTree
# -- Läufe Sätze (vor=,g=,stoss=,kraft=,duck=,kp=,kd= für hoch; andere Namen direkt)
var main; var lab; var a
func _initialize():
	a = OS.get_cmdline_user_args(); main = load("res://main.tscn").instantiate(); root.add_child(main); current_scene = main; _l()
func warte(s):
	for i in int(s*120): await physics_frame
func _l():
	for i in 20: await process_frame
	lab = main.roboter; lab.open(); lab.set_variante("kp"); await warte(0.3); lab.set_power(true)
	var rng := RandomNumberGenerator.new(); rng.seed = 3
	for satz in a.slice(1):
		var vor := 1.0
		for x in satz.split(","):
			var k = x.split("=")
			if k[0] == "g": lab.set_groesse(float(k[1]))
			elif k[0] == "vor": vor = float(k[1])
			elif k[0] in lab.bew.sprung.HOCH: lab.bew.sprung.HOCH[k[0]] = float(k[1])
			elif k[0] in lab.bew.sprung: lab.bew.sprung.set(k[0], float(k[1]))
		var H = lab.bew.sprung.HOCH.duplicate(); var S = lab.bew.sprung; var K = S.KRAFT; var N = S.NICK; var D = S.DUCK_H
		var g = sqrt(lab.model.g); var z := []; var um := 0; var mumin := 1.0; var ho := 0.0; var we := 0.0
		for l in int(a[0]):
			var e := 0.012 if l > 0 else 0.0
			S.KRAFT = K*(1+rng.randfn(0,e)); S.NICK = N*(1+rng.randfn(0,e)); S.DUCK_H = D*(1+rng.randfn(0,e))
			for k in ["kraft","duck","stoss"]: S.HOCH[k] = H[k]*(1+rng.randfn(0,e))
			lab.stop_all(); lab.model.root_xf = lab.starts["start"]; lab.reset(); await warte(0.9*g)
			lab.manual = Vector3(0, vor, 0); lab.bew.cmd = lab.manual
			var u0 = lab.bew.umgefallen; lab.bew.springen()
			var mu := 1.0; var t := 0
			while lab.bew.mode == "sprung" and t < 600*g:
				await physics_frame; t += 1; mu = minf(mu, lab.model.body_xf().basis.y.y)
			lab.manual = Vector3.ZERO; await warte(0.4*g)
			if lab.bew.umgefallen > u0 or lab.model.body_xf().basis.y.y < 0.9: um += 1
			mumin = minf(mumin, mu); ho += S.hoch/int(a[0]); we += S.weit/int(a[0]); z.append("%.2f" % mu)
		S.KRAFT = K; S.NICK = N; S.DUCK_H = D; S.HOCH = H
		print("SPRUNG %s um %d/%s hoch %.2f weit %.2f | %s" % [satz, um, a[0], ho, we, " ".join(z)])
	quit()
