extends RefCounted
## «Die Karte des Grossvaters» – Kapitel 7, PROBESTÜCK (22.12.2026): der verborgene Spalt hinter der Zeichen-Wand und das erste
## Stück des verwinkelten Tals bis zur Blumenwiese am Bach. NICHT im Kapitelwähler (kit_abenteuer.gd KAPITEL_PROBE), Start nur
## über den Entwickler-Aufruf {"action": "kit", "do": "start", "kapitel": 7, "name": …}. Noch keine Dialoge, Rätsel, Stimmen.
## [s, q] = Tal-Koordinaten [x, z] wie Kapitel 6. Gelände: kit_k7_gelaende.gd, Bild: kit_k7_welt.gd, Regeln: kit_k7.gd.

const KAPITEL := 7
const TITEL := ""
const ENDE := ""
const ACHSE := [Vector2(0.0, 0.0), Vector2(1.0, 0.0)]
const LAGER := Vector2(-760.0, 540.0)
const START := {"wetter": "clear", "stunde": 8.6}
const DATUM := {"year": 2026, "month": 6, "day": 16}      # early summer
const BODEN := "res://scripts/k7_boden.gd"
const ROLLEN := ["enkelin", "enkel", "tochter", "sohn"]
const ROLLE_NAME := {"enkelin": "Enkelin", "enkel": "Enkel", "tochter": "Tochter", "sohn": "Sohn"}


static func bezug(rolle: String) -> Dictionary:
	return preload("res://scripts/kit_k6_daten.gd").bezug(rolle)


const DINGE := []
const AKTIONEN := []
const FUNDE_ALLE := []
const FUNDE := {}
const ABZEICHEN := {}
const SPRECHER := {}
const WEG_BREITE := 60.0                                   # no pulling back onto the way: the walls guide
const WEG := [[-1404.0, 886.0], [-1406.0, 910.0]]
const WEGE := {}
const CHECKPOINTS := {"start": [-1404.6, 886.5], "tal": [-1412.0, 916.0]}
const SZENEN := [
	{"id": "s01_spalt", "titel": "", "start": [-1404.6, 886.5], "blick": [-1406.5, 893.0], "schritte": [
		{"ziel": "", "bis": "ort:-1408.0,912.5,2.6", "hinweise": []},
		{"film": [                                         # the first look into the valley: out of the dark, slowly up
			{"t": 0.0, "k": "shot", "art": "reveal", "tal": [-1411.5, 915.0], "h": 0.9, "blick_tal": [-1440.0, 930.0, 3.2], "d": 6.0, "blende": 1.2},
			{"t": 6.0, "k": "balken", "an": false}]},
		{"checkpoint": "tal"},
		{"ziel": "", "bis": "ort:-1543.0,933.0,6.0", "hinweise": []},
		{"ziel": "", "bis": "aktion:nie", "hinweise": []}]}]
