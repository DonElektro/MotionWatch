extends RefCounted
## Nr. sim-63 «Menüs als Seiten»: was auf den Seiten steht – Wichtiges, «Mehr <Name>», kurze Namen, Text hinter dem ⓘ.

const T := preload("res://scripts/i18n.gd")
const WICHTIG := {}                                   # Gruppe -> ids und Teile, die gleich sichtbar sind
const NAMEN := {}                                     # langer Name eines Teils («title») -> kurzer
const KURZ := {}                                      # id einer Einstellung -> kurzer Name


static func ordnen(_main) -> void:
	"""ein Aufruf in main_menues.gd nach _fine_flatten; Namen der Teile: Meta «anzeige» am Inhalt setzen, dann sein «paint» rufen"""
	pass


static func titel(b: Control) -> String:
	"""der Name im Kopf der Seite"""
	return str(b.get_meta("anzeige", T.t(str(b.get_meta("title", "")))))


static func info(_b: Control) -> String:
	"""die Erklärung hinter dem ⓘ neben dem Seitentitel; leer = kein ⓘ"""
	return ""


static func suchtext(it: Array) -> String:
	"""worin die Suche sucht (it = Eintrag aus main.ui_items): kurzer und langer Name"""
	return str(it[1])
