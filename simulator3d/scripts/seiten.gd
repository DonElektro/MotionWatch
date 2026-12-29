extends Node
## Nr. sim-63 «Menüs als Seiten»: eine Karte oder ein Teil des Bedienfelds geht als eigene Seite auf («‹ Zurück», grosser Titel).
## Der Inhalt wird dabei umgehängt und kommt beim Zurück genau an denselben Platz; kein Menü wird neu gebaut.
## Alle Sprünge laufen über UI.set_open / UI.set_sub_open (ui_style.gd), darum landen sie von selbst auf der richtigen Seite.
## Zeichen am Inhalt (body): Meta «seite» = angemeldet · «auf_seite» = liegt gerade auf einer Seite · «immer_offen» = Klappe ohne eigene
## Seite, ihr Inhalt steht offen in der Seite darüber (setzt seiten_inhalt.gd ordnen()) · «anzeige» = sichtbarer Name (sonst «title»).

var main
var flach := false:                                   # true = alte Klappen am Platz (Suche, Messen in Tests)
	set(v):
		flach = v


func setup(_m, _outer: Control, _uebersicht: ScrollContainer) -> void:
	"""aus main_menues.gd: die Seite neben dem Rollfeld der Übersicht"""
	main = _m


func anmelden(_b: Control) -> void:
	"""jede Karte und jeder Teil (_fold_setup)"""
	pass


func klappe(_b: Control, _open: bool) -> bool:
	"""von ui_style.gd: true = als Seite erledigt, false = wie früher am Platz klappen"""
	return false


func auf(_b: Control) -> void:
	"""den Inhalt als Seite zeigen; liegt er schon unter der offenen Seite, bleibt diese"""
	pass


func zurueck() -> bool:
	"""eine Ebene höher; false = schon auf der Übersicht"""
	return false


func heim() -> void:
	"""ganz zurück, alles am alten Platz"""
	pass


func pfad() -> Array:
	"""die Namen der offenen Seiten von aussen nach innen (lange Namen, «title»)"""
	return []


func rollfeld() -> ScrollContainer:
	"""das gerade sichtbare Rollfeld (Übersicht oder Seite)"""
	return main.ui_box.get_parent() as ScrollContainer if main != null and main.ui_box != null else null


func offen(_b: Control) -> bool:
	"""liegt dieser Inhalt gerade auf einer Seite?"""
	return false


func eltern(_b: Control) -> Control:
	"""der Inhalt (Karte oder Teil), in dem dieser Teil steht; null = Karte"""
	return null


func merken() -> Array:
	"""die offenen Seiten, für wieder() nach einem Umbau"""
	return []


func wieder(_p: Array) -> void:
	pass


func pruefen() -> void:
	"""nach _apply_simple: eine Seite, deren Zeile es nicht mehr gibt, geht zu"""
	pass


func stil() -> void:
	"""nach einem Wechsel von Stil oder Sprache"""
	pass
