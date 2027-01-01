extends SceneTree
## Test: die zehn Tier-Dateien modelle/<art>_glb.bin liegen mit gzip gepackt im Paket (haeuser-3, 01.01.2027), der Inhalt ist
## Byte für Byte derselbe wie vorher. Ohne Bild, ohne Welt:
##   cd simulator3d && HOME=<test-home> <godot> --headless --path . -s "$PWD/../werkzeuge/tier_packen_test.gd" -- --no-update
## Geprüft:
##   · Datei gepackt und kleiner; entpackt dieselbe Prüfsumme (SHA-256) und Grösse wie ungepackt auf main (fest in ALT)
##   · tier_modell.gd _datei_laden(): gepackt und ungepackt (dieselbe Datei, entpackt daneben gelegt) geben gleiche Bytes; daraus
##     entstehen dasselbe Netz, dasselbe Skelett, dieselben Bewegungen und Kennzahlen
##   · fehlende Datei: leer, kein Absturz (dann bleiben die Grundformen, so auf dem Pi)
##   · Maggie bleibt ungepackt (maggie_modell.gd, maggie_fein.py lesen ihre Datei direkt)
##   · Exporte: «modelle/*.bin» ist überall dabei; die Vorlage «Linux Pi» lässt genau diese zehn weg und nimmt Maggie mit
## --zeit: dazu die Ladezeit je Tier, ungepackt / gepackt (Mitte von 15 Läufen).

const TierModell = preload("res://scripts/tier_modell.gd")
const ALT := {
	"dachs": ["1e1a9659069866caa73e2b3f8e6f70684ccf8975e71ba512278a2e1d043c0014", 745756],
	"fuchs": ["0ed34e1b7d0ce5c307e721a2d3d84a5f3ed54c009e68b9654ff92826e75ce69f", 802704],
	"hase": ["2976d7c633ccbbef13bc43122dd532af807aac9472e9b42ac9562f04e3d19e8e", 745748],
	"hund_husky": ["62cd0c9b82e16a28f1bb4b7dc2662ddb1c7ace304d9d0cb334a949e40baf3e4f", 782956],
	"hund_shiba": ["c75e597dea20deb2c620e620b3bc8d39eb88158c314be41494db124fee885bb8", 739076],
	"igel": ["2e4e5353f5c0f86ef3ecb7cd93ceead9f2fded027a480b4cdee070619e91128a", 1616864],
	"katze": ["ba7948420a75cc750b9cfd24ce92576f08f96cdfa0774b0486db3364b126bf83", 745752],
	"reh": ["0002b1ebd22ddca2a772f9a30a76efe9d43e70a2621a58b0d017ed46ec4127e5", 818048],
	"wildschwein": ["09f270fa66953bd72e745610ecb721679e69adc884710dcc033bbcdfa3d463bf", 762924],
	"wolf": ["b9590af533f9a75e8fea53c7260cfc769823d26752bfe02c2f605f0fd658d185", 819840],
}
var errs := 0


func ok(was: String, gut: bool) -> void:
	if gut:
		print("  ok ", was)
	else:
		errs += 1
		print("  FEHLER ", was)


func _initialize() -> void:
	_run.call_deferred()


func sha(b: PackedByteArray) -> String:
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	h.update(b)
	return h.finish().hex_encode()


func szene(b: PackedByteArray) -> Array:
	"""[Fingerabdruck von Netz, Skelett und Bewegungen, Kennzahlen]"""
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	if b.is_empty() or doc.append_from_buffer(b, "", st) != OK:
		return []
	var sc := doc.generate_scene(st)
	var mi: MeshInstance3D = sc.find_children("*", "MeshInstance3D", true, false)[0]
	var sk: Skeleton3D = sc.find_children("*", "Skeleton3D", true, false)[0]
	var ap: AnimationPlayer = sc.find_children("*", "AnimationPlayer", true, false)[0]
	var aus := [hash(mi.mesh.surface_get_arrays(0)), sk.get_bone_count()]
	for n in ap.get_animation_list():
		var a := ap.get_animation(n)
		var z := 0
		for i in range(a.get_track_count()):
			z += a.track_get_key_count(i)
		aus.append([n, a.length, a.get_track_count(), z])
	aus.append(st.json["scenes"][0].get("extras", {}).get("moveeye", {}))
	sc.free()
	return aus


func _mitte(a: Array) -> float:
	a.sort()
	return a[a.size() / 2]


func _zeit(datei: String) -> Array:
	"""[lesen (mit entpacken) ms, bauen ms]"""
	var l := []
	var b := []
	for i in range(15):
		TierModell._cache.erase(datei)
		var t0 := Time.get_ticks_usec()
		var e: Dictionary = TierModell._datei_laden(datei)
		var t1 := Time.get_ticks_usec()
		var doc := GLTFDocument.new()
		var st := GLTFState.new()
		doc.append_from_buffer(e["bytes"], "", st)
		var sc := doc.generate_scene(st)
		b.append((Time.get_ticks_usec() - t1) / 1000.0)
		l.append((t1 - t0) / 1000.0)
		sc.free()
	return [_mitte(l), _mitte(b)]


func _run() -> void:
	# ungepackte Kopien ausserhalb des Projekts, von res://modelle/ aus erreichbar
	var tmp := ProjectSettings.globalize_path("user://tier_packen_test")
	DirAccess.make_dir_recursive_absolute(tmp)
	var tiefe := ProjectSettings.globalize_path("res://modelle").trim_prefix("/").split("/").size()
	var weg := "../".repeat(tiefe) + tmp.trim_prefix("/") + "/"
	var benutzt := {}
	for k: String in TierModell.VARIANTEN:
		for v: Dictionary in TierModell.VARIANTEN[k]:
			benutzt[v["datei"]] = true
	for datei: String in ALT:
		var roh := FileAccess.get_file_as_bytes("res://modelle/%s_glb.bin" % datei)
		ok("%s: gepackt (%d statt %d Bytes)" % [datei, roh.size(), ALT[datei][1]], roh.size() > 2 and roh[0] == 0x1f and roh[1] == 0x8b and roh.size() < int(ALT[datei][1]))
		var b: PackedByteArray = TierModell._datei_laden(datei)["bytes"]
		ok(datei + ": entpackt Byte für Byte wie vorher", b.size() == int(ALT[datei][1]) and sha(b) == ALT[datei][0])
		var f := FileAccess.open("%s/%s_glb.bin" % [tmp, datei], FileAccess.WRITE)
		f.store_buffer(b)
		f.close()
		var u: PackedByteArray = TierModell._datei_laden(weg + datei)["bytes"]
		ok(datei + ": ungepackt geladen dieselben Bytes", not u.is_empty() and u == b)
		var s1 := szene(b)
		ok(datei + ": gleiches Netz, Skelett, Bewegungen, Kennzahlen", s1.size() > 4 and not (s1[-1] as Dictionary).is_empty() and s1 == szene(u))
		ok(datei + ": wird von tier_modell.gd benutzt", benutzt.has(datei))
		if "--zeit" in OS.get_cmdline_user_args():
			var zu := _zeit(weg + datei)
			var zg := _zeit(datei)
			print("ZEIT %s: lesen %.1f -> %.1f ms, bauen %.1f -> %.1f ms, zusammen %.1f -> %.1f ms" % [datei, zu[0], zg[0], zu[1], zg[1], zu[0] + zu[1], zg[0] + zg[1]])
		DirAccess.remove_absolute("%s/%s_glb.bin" % [tmp, datei])
	DirAccess.remove_absolute(tmp)
	ok("fehlende Datei: leer, kein Absturz", (TierModell._datei_laden("gibt_es_nicht")["bytes"] as PackedByteArray).is_empty())
	ok("Maggie bleibt ungepackt", FileAccess.get_file_as_bytes("res://modelle/maggie_hund_glb.bin").slice(0, 4).get_string_from_ascii() == "glTF")
	var cf := ConfigFile.new()
	ok("export_presets.cfg lesbar", cf.load("res://export_presets.cfg") == OK)
	var pi := false
	for i in range(20):
		var s := "preset.%d" % i
		if not cf.has_section(s) or str(cf.get_value(s, "name")) == "Roboter-Labor Web":
			continue
		ok("Export «%s»: modelle/*.bin dabei" % cf.get_value(s, "name"), str(cf.get_value(s, "include_filter")).contains("modelle/*.bin"))
		if cf.get_value(s, "name") == "Linux Pi":
			pi = true
			var muster := str(cf.get_value(s, "exclude_filter")).split(",")
			var fehlt := func(d: String) -> bool:
				for m in muster:
					if ("modelle/%s_glb.bin" % d).match(m.strip_edges()):
						return true
				return false
			ok("Pi: die zehn bleiben wie bisher weg (dort die Grundformen)", ALT.keys().all(fehlt))
			ok("Pi: Maggie ist dabei", not fehlt.call("maggie_hund"))
	ok("Vorlage «Linux Pi» gefunden", pi)
	if errs == 0:
		print("Tier-Packen-Test OK")
	else:
		printerr("SCRIPT ERROR: Tier-Packen-Test: %d Fehler" % errs)
	quit(1 if errs > 0 else 0)
