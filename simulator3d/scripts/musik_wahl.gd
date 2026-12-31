extends Node
## Spiel-Ton, Auswahl «Musik» (Nr. sim-78): Ruhig (wie früher), drei Wanderstücke, Abwechselnd oder Radio Pilatus. Ein Kind von klang.gd.
##   * Die Stücke ersetzen nur die ruhige Wandermusik (musik_…, kit_explore), Spannung, Action und Entdeckung behalten ihre Musik. Sie sind
##     nicht im Programm: erst wer eines wählt, lädt es (PFAD, mit Prüfsumme) nach user://musik/. Geht das nicht: Hinweis, dann «Ruhig».
##   * Radio nur im Browser (dort spielt ein <audio> der Seite, RADIO_JS). Es läuft durch, auch beim freien Wandern, andere Musik schweigt,
##     Geräusche bleiben. Kein Netz oder Sender weg: Hinweis, dann «Ruhig». In Testläufen und Überwachung still (klang.gd still()).
##     Spielt MoveEye schon Radio, bleibt es hier aus. Nach dem Laden der Seite braucht der Browser einmal Tippen («tippen»).
##   * Die Adresse des Senders kommt aus dem offenen Verzeichnis radio-browser.info, dazu eine Reserve (wie radio/index.html).
## Lizenzen: klang/LIZENZEN.txt. Bau: werkzeuge/musik/vorschau.py --ganz. Test: musik_wahl_test.gd (nie mit dem echten Internet).

const T = preload("res://scripts/i18n.gd")
const PFAD := "https://raw.githubusercontent.com/DonElektro/MotionWatch/main/simulator3d/pakete/musik/"
# Kennung -> [Titel, Grösse, SHA-256] der Datei <Kennung>.ogg; nach jedem Bau nachführen (musik_wahl_test.gd prüft es)
const STUECKE := {
	"wahl_teller": ["Teller of the Tales", 1715444, "fa7784361e2a715ae34183868dbd702463da12d0026b86027d1a77ea1867ff9e"],
	"wahl_pippin": ["Pippin the Hunchback", 1938966, "09591a11494e3dbae80194b172d8833095c1fcff527aa29036516834918e850c"],
	"wahl_fiddles": ["Fiddles McGinty", 1896044, "2cc3939b5cbeb2c04b492e5a749ee75f03bc88a34a1b4a699dfe3e9bb5e74d77"]}
const AB := "abwechselnd"
const RADIO := "radio"
const RADIO_NAME := "Radio Pilatus"
const RESERVE := "https://stream.streambase.ch/radiopilatus/mp3-192/direct/"
const RADIO_JS := "(function(){ if (window.mwSimRadio) return;
var ton = new Audio(), S = {st:'aus', an:false}, nr = 0, uhr = 0, v = 0, adr = ['@@reserve'], N = '@@name';
ton.preload = 'none';
function trennen(){ clearTimeout(uhr); v++; ton.pause(); if (ton.hasAttribute('src')) { ton.removeAttribute('src'); ton.load(); } }
function weiter(){ if (!S.an) return; nr++; v++; if (nr < adr.length) verbinde(); else { trennen(); S.an = false; S.st = 'fehlt'; } }
function warte(){ clearTimeout(uhr); uhr = setTimeout(weiter, 15000); }
function verbinde(){ S.st = 'verbindet'; warte(); ton.src = adr[nr]; var w = ++v, p = ton.play();
  if (p) p.catch(function(e){ if (w !== v || e.name === 'AbortError') return; if (e.name === 'NotAllowedError') { clearTimeout(uhr); S.st = 'tippen'; } else weiter(); }); }
ton.addEventListener('playing', function(){ if (S.an) { clearTimeout(uhr); nr = 0; S.st = 'spielt'; } });
ton.addEventListener('waiting', function(){ if (S.an) { S.st = 'verbindet'; warte(); } });
ton.addEventListener('ended', weiter);
ton.addEventListener('error', function(){ if (S.an && ton.hasAttribute('src') && S.st === 'spielt') weiter(); });
['pointerup', 'touchend', 'keydown'].forEach(function(a){ window.addEventListener(a, function(){ if (S.an && S.st === 'tippen') verbinde(); }, true); });
window.addEventListener('pagehide', function(){ S.an = false; trennen(); S.st = 'aus'; });
function suche(i){ var sv = ['de1', 'de2', 'all']; if (i >= sv.length || !window.fetch) return;
  fetch('https://' + sv[i] + '.api.radio-browser.info/json/stations/search?name=' + encodeURIComponent(N) + '&countrycode=CH&hidebroken=true&order=votes&reverse=true&limit=10')
  .then(function(r){ if (!r.ok) throw new Error(r.status); return r.json(); })
  .then(function(l){ var n = l.filter(function(s){ return String(s.name).trim().toLowerCase() === N.toLowerCase(); }).map(function(s){ return String(s.url_resolved || s.url || ''); })
    .filter(function(u){ return /^https:\\/\\//.test(u); }).slice(0, 2); if (n.length && !S.an) adr = n.concat(n.indexOf(adr[adr.length - 1]) < 0 ? [adr[adr.length - 1]] : []); })
  .catch(function(){ suche(i + 1); }); }
var pi = false;
function frage(){ if (!@@moveeye) return; fetch('/api/radio?on=1', {cache: 'no-store'}).then(function(r){ return r.json(); }).then(function(j){ pi = !!(j && j.on); }).catch(function(){}); }
window.mwSimRadio = { start: function(){ if (S.an) return; S.an = true; nr = 0; verbinde(); }, stop: function(){ S.an = false; trennen(); S.st = 'aus'; },
  laut: function(x){ ton.volume = Math.max(0, Math.min(1, x)); }, stand: function(){ return S.st; },
  moveeye: function(){ try { var P = window.top.mwRadioP; if (P && P.S && P.S.on) return true; } catch (e) {} return pi; } };
suche(0); frage(); setInterval(frage, 15000); })();"

static var test_ordner := ""             # Tests: von hier statt aus dem Netz
static var test_radio = null             # Tests: {"start", "stop", "stand", "moveeye", "laut"} statt des Browsers

var klang                                # klang.gd
var main
var wahl := ""                           # "" = Ruhig | wahl_… | abwechselnd | radio
var ruhe := false                        # diesmal geht es nicht: bis zum nächsten Wählen oder Start «Ruhig»
var laedt := ""
var radio_an := false
var _jetzt := ""                         # Abwechselnd: das laufende Stück
var _bis := 0.0
var _t := 0.0
var _gesagt := ""


func optionen() -> Array:
	var o := [["", "Ruhig"]]
	for k in STUECKE:
		o.append([k, STUECKE[k][0]])
	o.append([AB, "Abwechselnd"])
	if radio_geht():
		o.append([RADIO, RADIO_NAME])
	return o


static func radio_geht() -> bool:
	return test_radio != null or OS.has_feature("web")


func setze(w: String) -> void:
	"""the owner chose (settings)"""
	wahl = w if w == "" or STUECKE.has(w) or w in [AB, RADIO] else ""
	ruhe = false
	_gesagt = ""
	_jetzt = ""
	klang.save()
	if STUECKE.has(wahl):
		holen(wahl)
	elif wahl == AB:
		_naechstes()


# ---- the pieces ------------------------------------------------------------------------------------------------------------
static func datei(k: String) -> String:
	"""the file of a piece on this computer, «» = not there yet"""
	var o := [OS.get_executable_path().get_base_dir().path_join("musik"), ProjectSettings.globalize_path("user://musik"),
			ProjectSettings.globalize_path("res://").path_join("pakete/musik")]
	if test_ordner != "":
		o = [test_ordner]
	for d in o:
		var p: String = str(d).path_join(k + ".ogg")
		if FileAccess.file_exists(p):
			return p
	return ""


func ersetze(nm: String) -> String:
	"""klang.gd musik_wahl(): what plays instead of nm ("" = nothing: the radio plays)"""
	if radio_an:
		return ""
	if ruhe or wahl == "" or wahl == RADIO or not (nm.begins_with("musik_") or nm == "kit_explore"):
		return nm
	if wahl != AB:
		return wahl if datei(wahl) != "" else nm
	if _jetzt == "" or _t > _bis or datei(_jetzt) == "":
		_naechstes()
	return _jetzt if _jetzt != "" and datei(_jetzt) != "" else nm


func _naechstes() -> void:
	var L: Array = STUECKE.keys()
	_jetzt = L[(L.find(_jetzt) + 1) % L.size()] if _jetzt != "" else L[randi() % L.size()]
	_bis = _t + 60.0
	if datei(_jetzt) == "":
		holen(_jetzt)
		for k in L:                                           # one that is here already plays in the meantime
			if datei(k) != "":
				_jetzt = k
				break
	if datei(_jetzt) != "":
		var e: Array = klang._stream(_jetzt)
		if not e.is_empty():
			_bis = _t + maxf(20.0, e[0].get_length() - 5.0)


func holen(k: String) -> void:
	"""load a piece once from the project"""
	if laedt != "" or datei(k) != "" or not STUECKE.has(k):
		return
	if test_ordner != "" or int(STUECKE[k][1]) <= 0 or DisplayServer.get_name() == "headless":
		_geht_nicht(T.t("Dieses Stück lässt sich gerade nicht laden, es spielt «Ruhig»."))
		return
	laedt = k
	var h := HTTPRequest.new()
	h.timeout = 60.0
	h.body_size_limit = int(STUECKE[k][1]) + 4096
	add_child(h)
	var gut := false
	if h.request(PFAD + k + ".ogg") == OK:
		var r: Array = await h.request_completed
		gut = int(r[0]) == HTTPRequest.RESULT_SUCCESS and int(r[1]) == 200 and ablegen(k, r[3])
	h.queue_free()
	laedt = ""
	if gut:
		klang._cache.erase(k)
	elif wahl == k or wahl == AB:
		_geht_nicht(T.t("Dieses Stück lässt sich gerade nicht laden, es spielt «Ruhig»."))


static func ablegen(k: String, b: PackedByteArray) -> bool:
	if b.size() != int(STUECKE[k][1]):
		return false
	var c := HashingContext.new()
	c.start(HashingContext.HASH_SHA256)
	c.update(b)
	if c.finish().hex_encode() != str(STUECKE[k][2]):
		return false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("user://musik"))
	var f := FileAccess.open("user://musik/" + k + ".ogg", FileAccess.WRITE)
	if f == null:
		return false
	f.store_buffer(b)
	f.close()
	return true


func _geht_nicht(text: String) -> void:
	ruhe = true
	if main != null:
		main.start_info = text


# ---- the radio (browser) ------------------------------------------------------------------------------------------------------
func _js(befehl: StringName):
	if test_radio != null:
		return test_radio[str(befehl)].call()
	return JavaScriptBridge.eval("window.mwSimRadio ? window.mwSimRadio.%s() : 'aus'" % befehl, true)


func radio_soll() -> bool:
	"""in games, stories and while exploring freely; never in tests, measurements or while watching"""
	if wahl != RADIO or ruhe or not radio_geht() or not klang.musik_an or not klang.ton_am_pc() or klang.still():
		return false
	if klang.kontext != "":
		return klang.kontext != "horror"
	return main.get("explore") != null and main.explore.person_on()


func tick(dt: float) -> void:
	_t += dt
	main = klang.main
	if main == null or not radio_geht():
		return
	var soll := radio_soll()
	if soll and not radio_an:
		if test_radio == null and not bool(JavaScriptBridge.eval("!!window.mwSimRadio", true)):
			var me := main.get_meta("web_moveeye", null) != null and bool(JavaScriptBridge.eval("/^\\/(demo|sim)/.test(location.pathname)", true))
			JavaScriptBridge.eval(RADIO_JS.replace("@@reserve", RESERVE).replace("@@name", RADIO_NAME).replace("@@moveeye", "true" if me else "false"), true)
		if bool(_js(&"moveeye")):
			_sag("moveeye", T.t("Das Radio läuft schon in MoveEye, hier bleibt es aus."))
			return
		radio_an = true
		_laut()
		_js(&"start")
	elif radio_an and not soll:
		radio_an = false
		_js(&"stop")
	if radio_an and Engine.get_process_frames() % 20 == 0:
		_laut()
		match str(_js(&"stand")):
			"tippen":
				_sag("tippen", T.t("Einmal tippen, dann spielt das Radio."))
			"fehlt":
				radio_an = false
				_js(&"stop")
				_geht_nicht(T.t("Das Radio ist gerade nicht erreichbar, es spielt «Ruhig»."))
		if radio_an and bool(_js(&"moveeye")):
			radio_an = false
			_js(&"stop")
			_sag("moveeye", T.t("Das Radio läuft schon in MoveEye, hier bleibt es aus."))


func _laut() -> void:
	var l := clampf(float(klang.vol["Musik"]) / 100.0, 0.0, 1.0)
	if test_radio == null:
		JavaScriptBridge.eval("window.mwSimRadio && window.mwSimRadio.laut(%.2f)" % l, true)


func _sag(art: String, text: String) -> void:
	if _gesagt != art:
		_gesagt = art
		main.start_info = text


func info() -> Dictionary:
	return {"wahl": wahl, "ruhe": ruhe, "laedt": laedt, "radio": radio_an, "stueck": _jetzt, "da": STUECKE.keys().filter(func(k): return datei(k) != "")}
