extends SceneTree
## Leichte Fassung des Köpfe-Pakets für schwache Rechner, Web und Handy (figur_kopf.gd, «Darstellung der Figur: Einfach»):
## (mit xvfb-run statt --headless: ohne Grafik gibt Godot die Blend Shapes nicht heraus)
##   cd simulator3d && HOME=<test-home> xvfb-run -a <godot> --path . -s "$PWD/../werkzeuge/koepfe_leicht.gd" -- pakete/koepfe_v1.zip pakete/koepfe_leicht_v1.zip
## Gleiche Auswahl wie die feine Fassung, weniger Dreiecke (feste Teile: LOD-Rechnung von Godot; Haare, Bart, Brauen: weniger, dafür
## breitere Strähnen). Bilder (halb so gross) danach: python3 werkzeuge/koepfe_paket.py --leicht-bilder <fein.zip> <leicht.zip>.
## Regler und Mimik bleiben. Netze als var_to_bytes (Name -> Felder), Verzeichnis: koepfe.json.

const ANTEIL := {"Haut": 0.30, "Augen": 0.5, "Zaehne": 0.5}     # Rest: 0.20
const KLEIN := 0.20


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var ein := args[0]
	var aus := args[1]
	var z := ZIPReader.new()
	if z.open(ein) != OK:
		printerr("Paket fehlt: ", ein)
		quit(1)
		return
	var man: Dictionary = JSON.parse_string(z.read_file("koepfe.json").get_string_from_utf8())
	var w := ZIPPacker.new()
	w.open(aus)
	var karten := {}                                              # Datei -> {Netz: [alte Nummern der Ecken]}
	var dateien := {}
	for k in man["koepfe"]:
		dateien[man["koepfe"][k]["file"]] = true
	for s in man["teile"]:
		dateien[man["teile"][s]["file"]] = true
	for d in dateien:
		var r := _datei(z.read_file(d))
		karten[d] = r[1]
		_rein(w, str(d).replace(".glb", ".bin"), var_to_bytes(r[0]))
		print("%-22s %6d -> %6d Dreiecke" % [d, r[2], r[3]])
	# Regler: je Geschlecht am Vorbild (gleiche Eckennummern in allen Köpfen: _datei wählt für «Haut» usw. überall gleich)
	for s in man["regler_netze"]:
		var vb := "kopf_%s_schlank.glb" % s
		man["regler_netze"][s] = _regler(w, z.read_file("regler_%s.bin" % s), "regler_%s.bin" % s, man["regler_netze"][s], karten[vb])
	for s in man["teile"]:
		var t: Dictionary = man["teile"][s]
		t["regler"] = _regler(w, z.read_file(t["regler_file"]), t["regler_file"], t["regler"], karten[t["file"]])
		t["file"] = str(t["file"]).replace(".glb", ".bin")
	for k in man["koepfe"]:
		man["koepfe"][k]["file"] = str(man["koepfe"][k]["file"]).replace(".glb", ".bin")
	man["leicht"] = true
	_rein(w, "LIZENZ.txt", z.read_file("LIZENZ.txt"))
	_rein(w, "koepfe.json", JSON.stringify(man, " ").to_utf8_buffer())
	w.close()
	z.close()
	print("%s: %.2f MB" % [aus, FileAccess.open(aus, FileAccess.READ).get_length() / 1048576.0])
	quit(0)


func _rein(w: ZIPPacker, n: String, b: PackedByteArray) -> void:
	w.start_file(n)
	w.write_file(b)
	w.close_file()


var _gleich := {}                     # Netz -> gewählte Dreiecke (Haut, Augen …: alle Köpfe dieselbe Auswahl, damit die Regler passen)


func _datei(b: PackedByteArray) -> Array:
	var n: Node = load("res://scripts/figur_paket.gd")._gen(b)
	var out := {}
	var ka := {}
	var vor := 0
	var nach := 0
	for m in n.find_children("*", "MeshInstance3D", true, false):
		var q: ArrayMesh = m.mesh
		var nm := str(m.name)
		var ar := q.surface_get_arrays(0)
		var bs: Array = q.surface_get_blend_shape_arrays(0) if q.get_blend_shape_count() > 0 else []
		var ix: PackedInt32Array = ar[Mesh.ARRAY_INDEX]
		var mat := str(q.surface_get_material(0).resource_name)
		vor += ix.size() / 3
		var P: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
		var ck := "%s|%d|%d" % [nm, P.size(), ix.size()]
		var fest: bool = nm in ["Haut", "Augen", "Zaehne", "Wimpern", "Brauen"]
		var neu: PackedInt32Array
		if fest and _gleich.has(ck):
			neu = _gleich[ck]
		elif mat in ["kopf_haar", "kopf_haerchen", "kopf_wimper"]:
			neu = _straehnen(P.size(), ix, 3 if mat == "kopf_haar" else 1 if nm.begins_with("Bart_") else 2)
		else:
			neu = _weniger(q, ar, bs, float(ANTEIL.get(nm, 0.7 if nm.begins_with("Hut_") else KLEIN)))
		if mat in ["kopf_haar", "kopf_haerchen", "kopf_wimper"]:
			P = _breiter(P, bs, ix, 1.9 if mat == "kopf_haar" else 1.15 if nm.begins_with("Bart_") else 1.6)
			ar[Mesh.ARRAY_VERTEX] = P
		if fest:
			_gleich[ck] = neu.duplicate()
		nach += neu.size() / 3
		# nur noch die benutzten Ecken
		var nr := PackedInt32Array()
		nr.resize(P.size())
		nr.fill(-1)
		var alt := PackedInt32Array()
		for i in range(neu.size()):
			var v := neu[i]
			if nr[v] < 0:
				nr[v] = alt.size()
				alt.append(v)
			neu[i] = nr[v]
		var fa := []
		fa.resize(Mesh.ARRAY_MAX)
		for a in range(Mesh.ARRAY_MAX):
			if ar[a] == null or a == Mesh.ARRAY_INDEX or (a == Mesh.ARRAY_TANGENT and mat != "kopf_haar"):
				continue
			fa[a] = _nur(ar[a], alt, P.size())
		fa[Mesh.ARRAY_INDEX] = neu
		var fb := []
		for i in range(bs.size()):
			var dp := PackedVector3Array()
			var dn := PackedVector3Array()
			var bp: PackedVector3Array = bs[i][Mesh.ARRAY_VERTEX]
			var N0: PackedVector3Array = ar[Mesh.ARRAY_NORMAL]
			var bn: PackedVector3Array = bs[i][Mesh.ARRAY_NORMAL]
			for v in alt:
				dp.append((bp[v] - P[v]).snapped(Vector3.ONE * 0.00005))
				dn.append((bn[v] - N0[v]).snapped(Vector3.ONE * 0.02))
			fb.append([str(q.get_blend_shape_name(i)), dp, dn])
		var sk := []
		for i in range(m.skin.get_bind_count()):
			sk.append([str(m.skin.get_bind_name(i)), m.skin.get_bind_bone(i), m.skin.get_bind_pose(i)])
		out[nm] = {"a": fa, "b": fb, "m": mat, "s": sk if nm == "Haut" else []}
		ka[nm] = alt
	n.free()
	return [out, ka, vor, nach]


func _nur(x, alt: PackedInt32Array, n: int):
	var k: int = x.size() / n
	var o = x.duplicate()
	o.resize(alt.size() * k)
	for i in range(alt.size()):
		for j in range(k):
			o[i * k + j] = x[alt[i] * k + j]
	return o


func _weniger(q: ArrayMesh, ar: Array, _bs: Array, anteil: float) -> PackedInt32Array:
	var im := ImporterMesh.new()
	var a2 := ar.duplicate()
	a2[Mesh.ARRAY_TANGENT] = null
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a2, [], {}, q.surface_get_material(0))
	im.generate_lods(25.0, 60.0, [])
	var ix: PackedInt32Array = ar[Mesh.ARRAY_INDEX]
	var best := ix
	for i in range(im.get_surface_lod_count(0)):
		var l := im.get_surface_lod_indices(0, i)
		if l.size() >= ix.size() * anteil * 0.72 and l.size() < best.size():
			best = l
	best = best.duplicate()
	var P: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]
	var P2: PackedVector3Array = im.get_surface_arrays(0)[Mesh.ARRAY_VERTEX]
	if P2.size() > P.size():                                       # Godot teilt Ecken (Normalen): zurück auf die ursprüngliche Ecke
		var wo := {}
		for i in range(P.size()):
			wo[P[i]] = i
		for i in range(best.size()):
			if best[i] >= P.size():
				best[i] = wo.get(P2[best[i]], 0)
	return best


func _bloecke(nv: int, ix: PackedInt32Array) -> Array:
	"""Strähnen: zusammenhängende Dreiecksfolgen [erste Ecke, letzte Ecke, erstes Dreieck, letztes Dreieck + 1]"""
	var out := []
	var a := 0
	var hi := -1
	var lo := 0
	for t in range(ix.size() / 3):
		var mi := mini(ix[t * 3], mini(ix[t * 3 + 1], ix[t * 3 + 2]))
		var ma := maxi(ix[t * 3], maxi(ix[t * 3 + 1], ix[t * 3 + 2]))
		if t > a and mi > hi:
			out.append([lo, hi, a, t])
			a = t
			lo = mi
			hi = ma
		elif t == a:
			lo = mi
			hi = ma
		hi = maxi(hi, ma)
		lo = mini(lo, mi)
	out.append([lo, hi, a, ix.size() / 3])
	return out


func _straehnen(nv: int, ix: PackedInt32Array, jede: int) -> PackedInt32Array:
	"""nur jede n-te Strähne, halb so viele Stücke entlang des Haares"""
	var o := PackedInt32Array()
	var b := _bloecke(nv, ix)
	for i in range(0, b.size()):
		if i % jede != 0 and not (jede == 3 and i % 3 == 1 and i % 2 == 0):
			continue
		var lo: int = b[i][0]
		var m: int = (int(b[i][1]) - lo + 1) / 2                    # Paare
		if m < 2 or (int(b[i][1]) - lo + 1) % 2 != 0 or int(b[i][3]) - int(b[i][2]) != (m - 1) * 2:
			for t in range(int(b[i][2]) * 3, int(b[i][3]) * 3):       # etwas anderes: ganz lassen
				o.append(ix[t])
			continue
		# Umlaufsinn wie im Original (sonst zeigt die Rückseite nach vorn und die Strähne wird dunkel)
		var e := [ix[int(b[i][2]) * 3] - lo, ix[int(b[i][2]) * 3 + 1] - lo, ix[int(b[i][2]) * 3 + 2] - lo]
		var auf: bool = (e[0] < e[1] and e[1] < e[2]) or (e[1] < e[2] and e[2] < e[0]) or (e[2] < e[0] and e[0] < e[1])
		var vor: bool = auf == (0 in e and 1 in e)
		var j := 0
		while j < m - 1:
			var k := mini(j + (2 if m > 4 else 1), m - 1)
			var p := lo + 2 * j
			var q := lo + 2 * k
			o.append_array([p, p + 1, q, p + 1, q + 1, q] if vor else [p, q, p + 1, p + 1, q, q + 1])
			j = k
	return o


func _breiter(P: PackedVector3Array, bs: Array, ix: PackedInt32Array, f: float) -> PackedVector3Array:
	var bp: Array[PackedVector3Array] = []
	for x in bs:
		bp.append(x[Mesh.ARRAY_VERTEX])
		x[Mesh.ARRAY_VERTEX] = null
	for b in _bloecke(P.size(), ix):
		var lo: int = b[0]
		if (int(b[1]) - lo + 1) % 2 != 0:
			continue
		for i in range(lo, int(b[1]), 2):
			var m := (P[i] + P[i + 1]) * 0.5
			var d := (P[i + 1] - P[i]) * 0.5 * (f - 1.0)
			for j in range(bp.size()):
				bp[j][i] -= d
				bp[j][i + 1] += d
			P[i] = m - (m - P[i]) * f
			P[i + 1] = m + (P[i + 1] - m) * f
	for j in range(bp.size()):
		bs[j][Mesh.ARRAY_VERTEX] = bp[j]
	return P


func _regler(w: ZIPPacker, roh: PackedByteArray, datei: String, reg: Dictionary, ka: Dictionary) -> Dictionary:
	var out := {}
	var neu := PackedByteArray()
	for nm in reg:
		out[nm] = {}
		var nr := {}
		for i in range(ka[nm].size()):
			nr[ka[nm][i]] = i
		for f in reg[nm]:
			var o := int(reg[nm][f][0])
			var c := int(reg[nm][f][1])
			var ix := roh.slice(o, o + c * 4).to_int32_array()
			var dv := roh.slice(o + c * 4, o + c * 28).to_float32_array()
			var i2 := PackedInt32Array()
			var d2 := PackedFloat32Array()
			for i in range(c):
				if nr.has(ix[i]):
					i2.append(nr[ix[i]])
					for j in range(6):
						d2.append(snappedf(dv[i * 6 + j], 0.00005 if j < 3 else 0.02))
			if i2.size() > 0:
				out[nm][f] = [neu.size(), i2.size()]
				neu.append_array(i2.to_byte_array())
				neu.append_array(d2.to_byte_array())
	_rein(w, datei, neu)
	return out
