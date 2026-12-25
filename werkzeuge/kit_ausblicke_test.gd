extends SceneTree
## Test der Ausblicke in den sieben Kapiteln (G4, kit_ausblicke.gd, kit_regie.gd ausblick()) und der Ankunft beim «Frei erkunden»
## (E3, erkunden_ankunft.gd), 24.12.2026. Echte Welt, ohne Bild:
##   cd simulator3d && HOME=/tmp/<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/kit_ausblicke_test.gd" -- --no-update --no-tour [--nur=2,5,e]
## 1  Daten: 1 bis 2 Stellen pro Kapitel, Szenen gibt es.
## 2  An jeder Stelle, im Gehen: der Ausblick beginnt von selbst, zeigt das Ziel frei im Bild, weich (Grad pro Bild), nie im Boden,
##    die Laufrichtung bleibt, danach steht wieder die Folgekamera; er kommt nur einmal.
## 3  Eigenes Umschauen beendet ihn sofort (unter 0.5 s), ebenso ein Sprung; «Bewegung reduzieren»: keiner; Lite: nur nahe Ziele.
## 4  Ankunft: nur beim Hineingehen, 3 bis 4 s, nur beim ersten Besuch, der Ort steht da, abschaltbar, nicht im Hospiz.
## CI: --fixed-fps 30
## Ende: «Ausblicke-Test OK» oder «SCRIPT ERROR: Ausblicke-Test: …».

const A = preload("res://scripts/kit_ausblicke.gd")

var errs: Array = []
var m = null
var k = null


func _init() -> void:
	_lauf.call_deferred()


func _warte(s: float) -> void:
	await create_timer(s, true, false, true).timeout


func pruef(ok: bool, was: String) -> void:
	print(("ok   " if ok else "FEHL ") + was)
	if not ok:
		errs.append(was)


func _im_bild(w: Vector3) -> bool:
	var c: Camera3D = m.view_cam
	var v: Vector3 = c.global_transform.affine_inverse() * w
	var th := tan(deg_to_rad(c.fov * 0.5))
	return v.z < -0.5 and absf(v.y / v.z) < th * 0.9 and absf(v.x / v.z) < th * 0.9     # (auch hochkant)


func _verfolge(r, uhr: Callable, lauf: Callable, max_s: float) -> Dictionary:
	"""einen laufenden Ausblick bis zum Ende: Dauer, grösste Drehung pro Bild, Boden, Ziel im Bild, Abweichung der Laufrichtung"""
	var o := {"dauer": 0.0, "dreh": 0.0, "schritt": 0.0, "boden": 99.0, "halt": 0, "bild": 0, "lauf": 0.0}
	var t0: float = uhr.call()
	var alt: Transform3D = m.view_cam.global_transform
	while r.ausblick_an() and float(uhr.call()) - t0 < max_s:
		await process_frame
		var x: Transform3D = m.view_cam.global_transform
		o["dreh"] = maxf(o["dreh"], rad_to_deg((-alt.basis.z).angle_to(-x.basis.z)))
		o["schritt"] = maxf(o["schritt"], alt.origin.distance_to(x.origin))
		o["boden"] = minf(o["boden"], x.origin.y - m.ground_y(x.origin.x, x.origin.z))
		alt = x
		if r.ausblick_an() and float(r._ab["k"]) > 0.97:
			o["halt"] += 1
			if _im_bild(r._ab["ziel"]):
				o["bild"] += 1
		o["lauf"] = maxf(o["lauf"], float(lauf.call()))
	o["dauer"] = float(uhr.call()) - t0
	return o


func _start(n: int) -> bool:
	m.control({"action": "kit", "do": "start", "kapitel": n, "rolle": "sohn", "name": "Test", "figur_test": true, "kette": false})
	for i in range(900):
		await _warte(0.1)
		k = m.kit
		if k != null and int(k.kapitel) == n and str(k.phase) == "spiel" and k.regie != null:
			await _warte(0.5)
			return true
	return false


func _szene(id: String) -> int:
	for i in range(k.daten.SZENEN.size()):
		if str(k.daten.SZENEN[i]["id"]) == id:
			return i
	return -1


func _hin(e: Dictionary) -> void:
	"""vor die Stelle, in Gehrichtung («von» -> Stelle), noch ohne Szene"""
	k.szene_i = -1
	var z: Vector3 = k.regie._p(e)
	var v: Vector3 = k.par.welt(float(e["von"][0]), float(e["von"][1]))
	var d := Vector3(z.x - v.x, 0, z.z - v.z).normalized()
	var p := z - d * minf(1.0, Vector2(z.x - v.x, z.z - v.z).length())
	k.film_hang = false
	k.figur.setzen(Vector3(p.x, 0, p.z), atan2(-d.x, -d.z))
	k.figur.geh_zu("boden")
	k.regie.hinter_figur()
	k._test = {}


func _los(e: Dictionary) -> bool:
	"""geht die Figur los, beginnt der Ausblick von selbst?"""
	k.szene_i = _szene(str(e["szenen"][0]))
	k.regie._ab_gesehen = {}
	k._test = {"ein": {"mv": [1.0, 0.0]}, "bis": k.uhr + 1.6}
	for i in range(240):
		await process_frame
		if k.regie.ausblick_an():
			return true
	return false


func _kapitel(n: int) -> void:
	pruef(await _start(n), "Kapitel %d startet" % n)
	for e in A.LISTE[n]:
		var w := "K%d %s" % [n, e["id"]]
		m.reduce_motion = "aus"
		_hin(e)
		await _warte(1.0)
		if not await _los(e):
			pruef(false, w + ": beginnt von selbst")
			var fp: Vector3 = k.figur.pos()
			var op: Vector3 = k.regie._p(e)
			var z: Vector3 = k.regie.ab_ziel(e)
			var zz: Vector3 = z - k.regie._tp
			var a: Array = k.regie._ab_ort(z, 1.0, 3.6)
			print("     warum: %.1f m weg, Zustand %s, Haltung %s, Phase %s, Karte %s, Winkel %.2f, Arm %.2f, Raum %s, frei %s, Hand %.1f, Decken %d, Art %s" % [
					Vector2(fp.x - op.x, fp.z - op.z).length(), k.figur.zustand, k.halt.haltung, k.phase, k.karte_an,
					absf(wrapf(atan2(-zz.x, -zz.z) - k.regie.yaw, -PI, PI)), k.regie._fegen(k.regie._tp, a[0], a[1]).x, k.regie._raum.is_empty(),
					k.regie._ab_frei(z, 60.0 if e.has("richtung_tal") else float(e.get("nah", 3.0))), k.uhr - k.regie.drag_t, k.regie._um_dk.size(), k.regie.art])
			continue
		var r = k.regie
		var alt := [null]
		var lauf := func() -> float:
			var mv: Vector2 = (k.get_meta("_ein", {}) as Dictionary).get("mv", Vector2.ZERO)
			if mv.length() < 0.1:
				return 0.0
			var f: Vector3 = -r._folge_b.z                      # geradeaus = wohin die Folgekamera schaut, und nie ein Ruck
			var ruck: float = absf((alt[0] as Vector2).angle_to(mv)) * 3.0 if alt[0] is Vector2 else 0.0
			alt[0] = mv
			return maxf(ruck, absf(Vector2(f.x, f.z).angle_to(mv)))
		var o: Dictionary = await _verfolge(r, func(): return k.uhr, lauf, 9.0)
		print("     %s: %.1f s, %.1f Grad / Bild, %.2f m / Bild, Boden %.2f m, Ziel %d / %d, Laufrichtung %.2f rad" % [w, o["dauer"], o["dreh"], o["schritt"],
				o["boden"], o["bild"], o["halt"], o["lauf"]])
		pruef(float(o["dauer"]) > 2.5 and float(o["dauer"]) < 7.0, w + ": dauert %.1f s" % o["dauer"])
		pruef(int(o["halt"]) > 10 and int(o["bild"]) >= int(o["halt"]) * 9 / 10, w + ": das Ziel ist im Bild")
		pruef(float(o["dreh"]) < 5.0 and float(o["schritt"]) < 0.8, w + ": weich")
		pruef(float(o["boden"]) > 0.2, w + ": nie im Boden")
		pruef(float(o["lauf"]) < 0.25, w + ": die Laufrichtung bleibt")
		pruef(str(r.art) == "folge" and m.view_cam.global_position.distance_to(r.ziel_figur()) < 6.5, w + ": danach wieder hinter der Figur")
		await _warte(1.0)
		pruef(not r.ausblick_an(), w + ": nur einmal")
		# Umschauen beendet ihn
		_hin(e)
		await _warte(1.0)
		if await _los(e):
			await _warte(1.2)
			var t1: float = k.uhr
			k._maus_look = Vector2(0.05, 0.0)
			while r.ausblick_an() and k.uhr - t1 < 3.0:
				await process_frame
			pruef(k.uhr - t1 < 0.5, w + ": Umschauen beendet ihn (%.2f s)" % (k.uhr - t1))
		# Bewegung reduzieren
		m.reduce_motion = "an"
		_hin(e)
		await _warte(1.0)
		pruef(not await _los(e), w + ": «Bewegung reduzieren» = keiner")
		m.reduce_motion = "aus"
		# Lite
		_hin(e)
		await _warte(1.0)
		var weit: bool = e.has("richtung_tal")
		var lite0 = Engine.get_meta("lite") if Engine.has_meta("lite") else null
		Engine.set_meta("lite", true)
		var an: bool = await _los(e)
		pruef(not (weit and an), w + ": Lite %s" % ("weit weg, keiner" if weit else "nah, " + ("ja" if an else "kein Platz")))
		if lite0 == null:
			Engine.remove_meta("lite")
		else:
			Engine.set_meta("lite", lite0)
	k.stop()
	await _warte(1.0)


func _gehen(p, von: Vector2, nach: Vector2) -> void:
	"""die Figur an einen Tal-Ort, Blick nach «nach»"""
	var b = m.scenes.data.get("bergtal", null)
	var a: Vector3 = b.WG(von.x, von.y, 0.0)
	var z: Vector3 = b.WG(nach.x, nach.y, 0.0)
	p.place(a)
	p.figur.setzen(p.figur.pos(), atan2(-(z.x - a.x), -(z.z - a.z)))
	p.regie.hinter_figur()


func _ankunft() -> void:
	m.set_scene("bergtal")
	await _warte(3.0)
	m.ex_ankunft = true
	m.ex_ankunft_da = []
	pruef(m.explore.frei_erkunden(), "Frei erkunden")
	var p = m.explore.person
	p.ex.view = "chase"
	await _warte(1.5)
	pruef(not p.regie.ausblick_an() and m.ex_ankunft_da.is_empty(), "wo man beginnt, kommt man nicht an")
	var gut := []
	var alle: Array = p.ankunft.orte()
	for o in alle:                                          # wo es offen ist: von welcher Seite?
		if gut.size() >= 3 or float(o[2]) > 60.0:
			continue
		for i in range(8):
			var v := Vector2.UP.rotated(TAU * i / 8.0)
			var von: Vector2 = o[1] + v * (float(o[2]) + 8.0)
			m.ex_ankunft_da = []
			_gehen(p, von, o[1])
			await _warte(0.8)
			if p.regie.ausblick_an():                        # (ein anderer Ort gleich daneben)
				continue
			_gehen(p, o[1] + v * (float(o[2]) - 6.0), o[1])
			await _warte(0.9)
			if p.regie.ausblick_an() and p.ankunft.letzter == str(o[0]):
				gut.append([o, v])
				break
	pruef(gut.size() >= 3, "Ankunft an %d Orten: %s" % [gut.size(), ", ".join(gut.map(func(g): return str(g[0][0])))])
	if gut.is_empty():
		return
	var o0: Array = gut[0][0]
	var v0: Vector2 = gut[0][1]
	var draussen: Vector2 = o0[1] + v0 * (float(o0[2]) + 8.0)
	var drinnen: Vector2 = o0[1] + v0 * (float(o0[2]) - 6.0)
	var hinein := func(an: bool) -> bool:
		_gehen(p, draussen, o0[1])
		await _warte(0.8)
		p.regie.ausblick_weg()
		_gehen(p, drinnen, o0[1])
		for i in range(40):
			await process_frame
			if p.regie.ausblick_an():
				return true
		return false
	m.ex_ankunft_da = []
	pruef(await hinein.call(true), "%s: beim Hineingehen" % o0[0])
	pruef(str(o0[0]) in m.ex_ankunft_da and p.sachen._msg.visible and p.sachen._msg.text != "", "der Name steht da: «%s»" % p.sachen._msg.text)
	p._test = {"v": Vector2(1, 0), "run": false, "left": 1.5}
	var hd: float = p.actor.heading
	var w: Dictionary = await _verfolge(p.regie, func(): return p.uhr, func(): return absf(wrapf(float(p.actor.heading) - hd, -PI, PI)), 9.0)
	print("     Ankunft: %.1f s, %.1f Grad / Bild, Boden %.2f m, Ziel %d / %d" % [w["dauer"], w["dreh"], w["boden"], w["bild"], w["halt"]])
	pruef(float(w["dauer"]) > 2.8 and float(w["dauer"]) < 4.2, "Ankunft dauert 3 bis 4 s (%.1f)" % w["dauer"])
	pruef(int(w["bild"]) >= int(w["halt"]) * 9 / 10 and int(w["halt"]) > 5, "Ankunft: der Ort ist im Bild")
	pruef(float(w["dreh"]) < 5.0 and float(w["boden"]) > 0.2, "Ankunft: weich, nie im Boden")
	pruef(float(w["lauf"]) < 0.1, "Ankunft: man geht geradeaus weiter")
	pruef(not await hinein.call(false), "Ankunft: nur beim ersten Besuch")
	m.ex_ankunft_da = []
	m.ex_ankunft = false
	pruef(not await hinein.call(false), "Ankunft: abschaltbar")
	m.ex_ankunft = true
	pruef(await hinein.call(true), "Ankunft: wieder an")
	await _warte(1.0)
	m.explore.orbit += 0.05
	await _warte(0.6)
	pruef(not p.regie.ausblick_an(), "Ankunft: Umschauen beendet sie")
	m.ex_ankunft_da = []
	m.horror.running = true
	m.horror.set_process(false)
	pruef(not await hinein.call(false), "Ankunft: nicht im Hospiz")
	m.horror.running = false
	pruef("ex_ankunft" in m.KEEP and "ex_ankunft_da" in m.KEEP, "Schalter und Orte bleiben gespeichert")
	var schalter := false
	for z in p.gestalten.INHALT["unterwegs"]:
		schalter = schalter or str(z[0]) == "ex_ankunft"
	pruef(schalter, "Schalter unter «Figur» → «Unterwegs»")


func _lauf() -> void:
	for n in range(1, 8):
		var L: Array = A.LISTE.get(n, [])
		pruef(L.size() in [1, 2], "Kapitel %d: %d Ausblicke" % [n, L.size()])
		var ids: Array = load("res://scripts/kit_k%d_daten.gd" % n).SZENEN.map(func(s): return str(s["id"]))
		for e in L:
			for s in e["szenen"]:
				pruef(s in ids, "K%d %s: Szene %s gibt es" % [n, e["id"], s])
	var nur := []
	for x in OS.get_cmdline_user_args():
		if str(x).begins_with("--nur="):
			nur = Array(str(x).substr(6).split(","))
	m = load("res://main.tscn").instantiate()
	root.add_child(m)
	for i in range(120):
		await process_frame
	await _warte(2.0)
	for n in range(1, 8):
		if nur.is_empty() or str(n) in nur:
			await _kapitel(n)
	if nur.is_empty() or "e" in nur:
		await _ankunft()
	if errs.is_empty():
		print("Ausblicke-Test OK")
		quit(0)
	else:
		for e in errs:
			printerr("SCRIPT ERROR: Ausblicke-Test: " + str(e))
		quit(1)
