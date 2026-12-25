extends "res://scripts/schlucht_optik.gd"
## Kapitel 4 «Nebel im Couloir»: kühler, feuchter Kalk mit wenig Moos, Geröll und Schutt im Lauf, oben karger Rasen, das Biwak aus
## Bruchstein. Nebel, Nebellücken, Wärmebild und Nacht setzt weiter kit_k4.gd (es läuft nach uns); im Nebel ändert das Licht hier nichts.


func werte() -> Dictionary:
	return {"ton": Vector3(0.53, 0.505, 0.455), "warm": Vector3(1.2, 1.02, 0.82), "moos": 0.45, "hell": 1.06, "nass": 0.55, "dunkel": 1.6, "nacht": 2.0, "schatten": 1.15, "erde": 0.42, "teil": 0.85, "kies": Vector3(0.25, 0.24, 0.215), "versatz": 0.6, "gras": 2.4,
			"blumen": 0.06, "farn": 26, "stein": Color(0.37, 0.355, 0.32),
			"licht": {"sonne": 1.5, "umgebung": 1.3, "belichtung": 1.0, "dunst": 0.0022, "sonne_farbe": Color(1.0, 0.9, 0.74),
				"umgebung_farbe": Color(0.7, 0.76, 0.84), "dunst_farbe": Color(0.82, 0.84, 0.85)}}


func rasen_bei(s: float, q: float, rel: float) -> float:
	var t: Vector2 = sch.tal(s, q)
	var n := _nz.get_noise_2d(t.x * 1.2, t.y * 1.2)
	var unten := 0.55 * smoothstep(0.0, 0.35, n + 0.12 * (absf(q) - 3.0)) * (1.0 - smoothstep(12.0, 20.0, s) * 0.55)
	var oben := smoothstep(47.0, 53.0, s) * (0.55 + 0.6 * n)
	return maxf(maxf(unten, oben), smoothstep(3.0, 6.0, rel) * 0.8)


func nass_bei(s: float, q: float) -> float:
	var n := _nz.get_noise_2d(s * 2.0, q * 2.0 + 55.0)
	return 0.3 * smoothstep(0.0, 0.5, n) + 0.35 * (1.0 - smoothstep(0.3, 1.4, absf(q + 1.2 * sin(s * 0.3)))) * (1.0 - smoothstep(40.0, 48.0, s))


func kahl(s: float, q: float) -> bool:
	return sch._kanal_bei(s, q) or (absf(s - 54.0) < 2.2 and absf(q - 2.4) < 2.7)


func _eigenes() -> void:
	# the cairns show the way in the fog: light stones without moss (bright like the old ones)
	var hell_mt := _fels(Vector3(0.9, 0.86, 0.76), 0.12, 0.8)
	_fels_extra.append(hell_mt)
	for n in par.holder.get_children():
		if n.has_meta("k4_zeichen") and str(n.get_meta("k4_zeichen")) == "steinmannli":
			for mi in n.get_children():
				if mi is MeshInstance3D and (mi as MeshInstance3D).material_override == fels_mt:
					_setzen(mi, "material_override", hell_mt)
