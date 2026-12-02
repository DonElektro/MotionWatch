extends RefCounted
## Kapitel 6 «Das versteckte Tal» (H6W, 29.11.2026): das Gelände westlich vom Bergtal-Rand – ohne Randproblem.
## Ein eigenes Höhenraster (4 m) für x −2048 … −896, z 64 … 1280 (Tal-Koordinaten wie bergtal.gd: x = Osten, z = Süden,
## Höhe = m ü. M. − 1500). Es ist nur da, solange die Welt von Kapitel 6 gebaut ist (kit_k6_welt.gd): dann schaut
## bergtal.H() in diesem Rechteck hier nach (bergtal.aussen_fn), sonst bleibt der Kartenrand wie bisher.
## Nahtlos: am Ostrand (x −896) und im Streifen bis x −944 sind die Höhen genau die des Bergtals (gleiche Rasterpunkte), am
## Nord-, Süd- und Westrand die des groben Vorlands von bergtal.gd (_apron, gleiche Dreiecke); zu diesen Rändern fällt das
## Gelände hinter den Graten mit höchstens 1.6 ab (keine Wand am Rand). Im Rechteck wird das Vorland ausgeschnitten, im
## Streifen x −1024 … −896 das Bergtal-Gelände.
## Form (Kapitel6_Entwurf.md, kapitel6_karte.png): ein Hängetal entlang einer Achse (der Talbach, von Süden nach Norden):
## Talende mit Seeli und Felskessel (Kerbe nach Südwesten zum Riedspitz) → Alpwiese → Talstufe (darin die Schlucht,
## kit_k6_schlucht.gd) → Urwald am Hangfuss → Klamm im Norden. Ostflanke bis zum Bergtal, im Süden ein Grat davor.
## Weg (WEG): vom Spalt am Tschingelspitz über das Felsband hinunter, durch den Urwald, die Schlucht hinauf, über die Wiese
## ans Talende; im Gelände als begehbare Bank eingeschnitten (ausser in der Schlucht: dort ihr eigener Boden).
## Schnittstelle für Kapitel 6 (H6S): hoehe(x, z), drin(x, z), ABSCHNITTE, WEG, ANKER (siehe AUFTEILUNG_K5_K6.md).

const Bt = preload("res://scripts/bergtal.gd")

const X0 := -2048.0
const X1 := -896.0
const Z0 := 64.0
const Z1 := 1280.0
const STEP := 4.0
const NX := 289                      # (X1 − X0) / 4 + 1
const NZ := 305                      # (Z1 − Z0) / 4 + 1
const XB := -1024.0                  # the edge of the Bergtal height map
const MISCH := [-896.0, -944.0]      # pure Bergtal east of the first, pure valley west of the second
const RAND := 48.0                   # band at the outer edges (to the apron)
const CHUNK := 128.0

# ---- the axis of the valley (the stream, downstream = to the north): [point, floor height, half width of the floor,
# east slope, west slope factor]. In the gorge reach the height is the rim of the Talstufe (the gorge cuts into it).
const ACHSE := [[Vector2(-1400, 862), 679.0, 14.0, 0.8, 1.0], [Vector2(-1384, 826), 676.0, 20.0, 0.8, 1.0],
		[Vector2(-1362, 796), 668.0, 30.0, 0.75, 1.0], [Vector2(-1345, 772), 657.0, 45.0, 0.7, 1.0],
		[Vector2(-1318, 747), 652.0, 60.0, 0.65, 1.0], [Vector2(-1302, 718), 650.0, 65.0, 0.6, 1.0],
		[Vector2(-1280, 690), 648.0, 60.0, 0.6, 1.0], [Vector2(-1264, 662), 645.0, 45.0, 0.6, 1.0],
		[Vector2(-1252.0, 640.0), 641.0, 30.0, 0.6, 1.0],
		[Vector2(-1248.4, 632.0), 642.0, 30.0, 0.6, 1.0], [Vector2(-1242.6, 619.5), 650.0, 30.0, 0.6, 1.0],
		[Vector2(-1231.7, 595.9), 632.0, 30.0, 0.6, 1.0], [Vector2(-1215.0, 559.5), 615.0, 30.0, 0.58, 1.0],
		[Vector2(-1202.5, 532.3), 598.0, 30.0, 0.56, 1.0], [Vector2(-1194.2, 514.1), 575.0, 30.0, 0.55, 1.0],
		[Vector2(-1190.0, 505.0), 563.0, 30.0, 0.55, 1.0],
		[Vector2(-1203, 470), 552.0, 28.0, 0.55, 1.0], [Vector2(-1222, 420), 540.0, 25.0, 0.55, 1.0],
		[Vector2(-1240, 360), 515.0, 20.0, 0.6, 1.0], [Vector2(-1252, 290), 485.0, 14.0, 0.7, 1.1],
		[Vector2(-1258, 220), 450.0, 8.0, 0.9, 1.3], [Vector2(-1260, 165), 412.0, 3.0, 1.5, 1.8],
		[Vector2(-1263, 100), 370.0, 3.0, 1.5, 1.8], [Vector2(-1265, 30), 340.0, 3.0, 1.2, 1.5]]

# the gorge (kit_k6_schlucht.gd, the same set as kit_schlucht.gd): s from the mouth (−1190, 505) up to the meadow
const SCHLUCHT := {"mitte": Vector2(-1190.0, 505.0), "achse": Vector2(-0.41722, 0.90881), "s": [-4.0, 150.0], "q": 30.0,
		"boden": [[-4.0, 562.6], [0.0, 563.0], [8.0, 564.0], [20.0, 567.0], [30.0, 569.0], [47.0, 574.0], [49.4, 575.4],
			[49.6, 587.5], [60.0, 589.0], [80.0, 594.0], [100.0, 600.0], [115.0, 604.5], [124.0, 609.5], [126.4, 610.0],
			[126.6, 630.0], [135.0, 633.0], [146.0, 639.0], [150.0, 641.0]],
		"breite": [[-4.0, 6.0], [0.0, 5.5], [12.0, 4.5], [30.0, 3.5], [45.0, 4.0], [55.0, 3.6], [80.0, 3.0], [100.0, 3.4],
			[118.0, 3.8], [130.0, 3.8], [140.0, 4.5], [150.0, 7.0]],
		# ramps (ledges along a wall): [s0, s1, q0, q1, h0, h1 (, s where h1 is reached)] - fall 1: the rib on the left; fall 2: up on the right,
		# behind the curtain over the shelf, up the gully on the left
		"rampen": [[20.0, 49.8, -3.6, -2.0, 567.0, 587.6], [104.0, 125.8, 2.0, 3.9, 601.2, 620.0, 123.4],
			[124.6, 126.45, -3.9, 3.9, 620.0, 620.0], [126.4, 144.0, -3.9, -2.2, 620.0, 638.6]],
		"faelle": [[49.5, 575.4, 587.5, 2.2], [126.5, 610.0, 630.0, 2.0]],     # [s, below, above, half width of the water]
		"vorhang": [124.4, -2.0, 2.0]}                                         # fall 2: the curtain stands at s, from q to q

# the way of the figure (valley x, z), from the cleft to the end of the valley; in the gorge: the gorge floor
const WEG := [Vector2(-856.0, 489.7), Vector2(-862.2, 490.9), Vector2(-873.1, 492.95), Vector2(-884, 495), Vector2(-905, 488), Vector2(-935, 474), Vector2(-962, 460), Vector2(-994, 444),
		Vector2(-1024, 430), Vector2(-1052, 414), Vector2(-1075, 400), Vector2(-1095, 392), Vector2(-1118, 396),
		Vector2(-1138, 410), Vector2(-1155, 432), Vector2(-1168, 458), Vector2(-1180, 482), Vector2(-1188.3, 501.3),
		Vector2(-1194.2, 514.1), Vector2(-1202.5, 532.3), Vector2(-1210.8, 550.5), Vector2(-1219.2, 568.6),
		Vector2(-1227.5, 586.8), Vector2(-1235.9, 605.0), Vector2(-1244.2, 623.2), Vector2(-1251.2, 638.4),
		Vector2(-1262, 660), Vector2(-1276, 683), Vector2(-1292, 705), Vector2(-1310, 728), Vector2(-1330, 755),
		Vector2(-1350, 776), Vector2(-1370, 796), Vector2(-1388, 818)]
# in the gorge the way goes [s, q] over the ramps: the rib beside the first fall (left), up on the right, behind the curtain
# of the second fall over the shelf, up the gully on the left
const WEG_SCHLUCHT := [[0.0, 0.0], [12.0, 0.0], [19.0, -1.6], [21.0, -2.8], [49.0, -2.8], [52.0, -1.0], [70.0, 0.0],
		[100.0, 0.5], [103.0, 2.9], [125.4, 2.9], [125.6, 1.5], [125.6, -1.5], [125.9, -3.0], [127.5, -3.0], [143.6, -3.0],
		[146.0, -1.0], [149.0, 0.0]]
const WEG_BREITE := 3.0              # half width of the bench along the way (the felsband: 2.5)

# the six sections: id, name, from, to (valley), time of day in the game (hours) - Kapitel6_Entwurf.md
const ABSCHNITTE := [
	{"id": "spalt", "name": "Der Spalt", "von": Vector2(-856.0, 489.7), "bis": Vector2(-905, 488), "zeit": [7.5, 8.3]},
	{"id": "felsband", "name": "Das Felsband", "von": Vector2(-905, 488), "bis": Vector2(-1095, 392), "zeit": [8.5, 9.5]},
	{"id": "urwald", "name": "Die alten Arven", "von": Vector2(-1095, 392), "bis": Vector2(-1190, 505), "zeit": [10.0, 11.5]},
	{"id": "schlucht", "name": "Wo das Wasser singt", "von": Vector2(-1190, 505), "bis": Vector2(-1252, 640), "zeit": [12.0, 13.5]},
	{"id": "alpwiese", "name": "Der Rastplatz", "von": Vector2(-1252, 640), "bis": Vector2(-1330, 755), "zeit": [15.0, 18.0]},
	{"id": "talende", "name": "Das neue Zeichen", "von": Vector2(-1330, 755), "bis": Vector2(-1390, 815), "zeit": [19.0, 20.25]}]

const SEELI := [Vector2(-1398, 852), 20.0, 13.0, 0.5]       # the little lake at the end (centre, half axes, turn)
const TUEMPEL := [Vector2(-1296, 728), 9.0, 6.0, -0.3]      # the pond in the meadow (cotton grass)
const KESSEL := Vector2(-1400, 862)                         # the centre of the cirque
const RIED_AZ := 250.0                                      # the Riedspitz seen from the end (degrees, 0 = north)

# anchors for the game (H6S): id -> [x, z, yaw (degrees, 0 = north / looking to −z)] (what it is: the comment). The height: hoehe() or, with the
# gorge, kit_k6_welt.punkt(id). Yaw = where the thing faces / where one looks from there.
const ANKER := {
	# section 1 (the passage: from the chamber of Kapitel 5 to the cleft)
	"gang_anfang": [-862.2, 489.7, 270.0],  # Gang: hier endet das Stück von Kapitel 5 (H5), weiter nach Westen
	"gang_eng_1": [-868.2, 492.0, 270.0],  # Gang: kriechen (0.55 m hoch, t 0.40–0.47)
	"gang_nische": [-872.2, 492.8, 0.0],  # Gang: Nische mit der Rauchquarz-Druse (nur im Lampenlicht)
	"gang_eng_2": [-877.1, 493.7, 270.0],  # Gang: kriechen (0.55 m hoch, t 0.72–0.79)
	"gang_ritze": [-881.2, 494.5, 180.0],  # Tagebuchseite 1: Dose in einer Ritze am Ende des Gangs (Maggie holt sie)
	"spalt": [-884.0, 495.0, 270.0],  # Ausgang des Gangs: der senkrechte Spalt (Felsplatten links und rechts, 1 m breit)
	"spalt_absatz": [-893.0, 492.0, 250.0],  # Felsabsatz draussen (Stille, erster Blick hinaus)
	"hufspuren": [-889.0, 493.0, 0.0],  # Hufspuren im Staub am Ausgang
	# section 2
	"gabelung": [-962.0, 460.0, 250.0],  # Rätsel 2: drei Steinhaufen an der Gabelung
	"gabelung_falsch": [-972.0, 476.0, 200.0],  # der falsche Abzweig: nach 20 m eine Kante
	"kanzel": [-1024.0, 434.0, 235.0],  # der erste Blick (Kanzel, Tagebuchseite 2 unter dem Steinmannli)
	"band_bruch": [-1068.0, 405.0, 250.0],  # das Band ist abgebrochen: Lücke 0.8 m, Gemsband an der Wand
	"gemsband_kanzel": [-1060.0, 380.0, 0.0],  # Aussichtspunkt «Gemsband-Kanzel» (Blick nach Norden zur Klamm)
	"stufe_hoch": [-1040.0, 422.0, 240.0],  # hohe Felsstufe (Maggie heben)
	# section 3
	"arve_1": [-1134.0, 414.0, 0.0],  # Rätsel 3: Arve, 2 Armlängen (30.11.: vom Steilhang an den Weg)
	"arve_2": [-1155.5, 425.0, 0.0],  # Rätsel 3: Arve, 2½ Armlängen (30.11.: vom Steilhang an den Weg, sanft erreichbar)
	"arve_3": [-1166.0, 440.0, 0.0],  # Rätsel 3: Arve, 3 Armlängen
	"arve_4": [-1173.0, 457.0, 0.0],  # Rätsel 3: Arve, 3½ Armlängen (30.11.: vom Steilhang an den Weg, sanft erreichbar)
	"arve_5": [-1174.0, 470.0, 0.0],  # Rätsel 3: die dickste Arve, 4 Armlängen (Zeichen auf 1.7 m, Wurzelloch mit Dose)
	"wurzelloch": [-1172.6, 471.2, 120.0],  # Tagebuchseite 3: Dose im Wurzelloch der dicksten Arve
	"moosblock": [-1186.0, 452.0, 300.0],  # Tierbeobachtung + Aussicht: Felsblock mit Moospolster über der Lichtung
	"lichtung": [-1206.0, 440.0, 0.0],  # die Lichtung (Rothirsch-Kuh mit Kalb, Fuchs)
	"hohle_laerche": [-1128.0, 458.0, 90.0],  # hohle Lärche (Vorratskammer einer Maus)
	"waldrand_fels": [-1196.0, 492.0, 200.0],  # Steinbock am Waldrand (schaut zurück zur Schlucht)
	# section 4 (in the gorge: [s, q] of SCHLUCHT in the note; x / z from them)
	"trittsteine": [-1196.9, 519.9, 204.0],  # Rätsel 4a: Trittsteine über die erste Gumpe (s 15–22)
	"steg": [-1194.8, 509.4, 204.0],  # Steg an der Wand: an der Schluchtmündung (s 4–9, q 2.5; wie das Spiel H6S)
	"spalt_brett": [-1194.6, 515.0, 204.0],  # Spalt im Boden mit Brett und Seil (s 9–13; wie das Spiel H6S)
	"erster_fall": [-1210.6, 550.0, 24.0],  # Erster Fall, 12 m (s 49.5); Rippe links hinauf (s 20–50)
	"echo": [-1220.0, 570.0, 24.0],  # Echo-Stelle (s 72)
	"wasseramsel": [-1224.0, 579.0, 24.0],  # Wasseramsel-Platz an der Gumpe (s 81)
	"kristallader": [-1229.0, 590.0, 294.0],  # Bergkristall in der Seitennische links (s 93, q −4.6)
	"luchs": [-1230.4, 602.0, 114.0],  # der Luchs schläft auf einem Absatz hoch in der rechten Wand (s 104, q 8, 14 m über dem Boden)
	"zweiter_fall": [-1242.8, 620.0, 24.0],  # Zweiter Fall, 20 m (s 126.5); Rätsel 4b: Vorhang s 124.4, Hohlraum dahinter
	"nische": [-1241.6, 619.8, 294.0],  # Tagebuchseite 4: Nische hinter dem Wasser (s 125.7, q −1)
	"astleiter": [-1246.0, 629.0, 24.0],  # Astleiter auf die Talstufe (s 136, q −3)
	# section 5
	"rastplatz": [-1318.0, 706.0, 160.0],  # der geheime Rastplatz unter dem überhängenden Block (Feuerring, Bank, Kerben)
	"skizze_ort": [-1302.0, 690.0, 205.0],  # Rätsel 5: hier passen Skizze und Talschluss (dünner Wasserfall zwischen zwei Zacken)
	"ammonit": [-1345.0, 700.0, 0.0],  # Fossil: Ammonit im Kalkblock
	"seelilien": [-1290.0, 712.0, 0.0],  # Fossil: Seelilien-Stielglieder im Bachkies
	"murmeltierbau": [-1282.0, 742.0, 0.0],  # Murmeltierbau (das Murmeltier, das zu spät kommt)
	"knochenplatte": [-1250.0, 736.0, 0.0],  # Felsplatte, auf die der Bartgeier den Knochen fallen lässt
	"wolf_halde": [-1452.0, 690.0, 90.0],  # Geröllhalde gegenüber: der Wolf zieht vorbei (200 m)
	"aussicht_block": [-1272.0, 708.0, 210.0],  # Block zum Hinaufklettern (Aussicht über die Wiese)
	# section 6
	"steinmannli_12": [-1386.0, 828.0, 220.0],  # das letzte Steinmannli vor der Wand
	"zeichen_wand": [-1404.0, 880.0, 340.0],  # die Kalkwand (20 × 30 m) mit dem neuen Zeichen; Blick von hier nach Norden
	"zeichen_stand": [-1398.0, 838.0, 160.0],  # Standort vor dem Seeli: hier wartet man auf das Streiflicht
	"talschluss": [-1420.0, 760.0, 160.0],  # Aussichtspunkt «Talschluss» (auf einem Block, Panorama im Abendlicht)
	"fluorit": [-1374.0, 838.0, 0.0],  # Fluorit im Blockschutt
	"wand_band": [-1418.0, 874.0, 200.0],  # das Band in der Wand, über das der Steinbock verschwindet
	"abspann": [-1392.0, 842.0, 200.0],  # Abspann-Bild: Figur und Maggie am Seeli, MoveEye auf einem Stein
}

# the passage from the chamber (H5, Kapitel 5 builds its first 5 m to x −862.2) to the cleft: inside a rock rib on the plateau.
# Floor from 745.0 (the chamber) down to the ground at the cleft; width and height along it [t 0 … 1, width, height]; two
# places where one has to crawl (0.55 m) - H6S: posture «Kriechen» there (gang_eng_1 / gang_eng_2).
const GANG_A := Vector2(-856.0, 489.7)                    # (the opening in the chamber; its first 6.2 m = the piece of K5)
const GANG_K5 := 0.218                                     # t where the piece of Kapitel 5 ends (x −862.2): walls and roof from here
const GANG_Y0 := 745.0
const GANG_B := Vector2(-884.0, 495.0)
const GANG_FORM := [[0.0, 0.9, 1.4], [0.22, 0.9, 1.4], [0.3, 1.0, 1.6], [0.37, 0.9, 1.5], [0.4, 0.8, 0.55], [0.47, 0.8, 0.55],
		[0.5, 1.1, 1.8], [0.6, 1.2, 2.0], [0.68, 0.9, 1.5], [0.72, 0.8, 0.55], [0.79, 0.8, 0.55], [0.82, 0.9, 1.7], [0.92, 1.0, 2.2],
		[1.0, 1.0, 3.0]]

# the chamber of Kapitel 5 (H5, kit_kammer.gd): its floor is flat at 745.0 round (−852, 490) - flat to 6.6 m, out to 11 m. In
# Kapitel 6 there is no gorge set of K5 that does it, so this world flattens the ground there (gy and the picture).
const KAMMER_PLATZ := [Vector2(-852.0, 490.0), 6.6, 11.0, 745.0]

# names H6S proposed (29.11. 10:15) -> the anchors here
const ALIAS := {"gang_ausgang": "spalt", "gemsband": "band_bruch", "wald_rand": "waldrand_fels", "gumpe1": "trittsteine",
		"fall1": "erster_fall", "fall2": "zweiter_fall", "leiter": "astleiter", "skizzen_platz": "skizze_ort",
		"talende_wand": "zeichen_wand", "seeli_ende": "zeichen_stand"}

# the 12 cairns (Steinmannli) of the grandfather: 1 exit, 3 Felsband, 2 forest, 2 gorge, 3 meadow, 1 end
const STEINMANNLI := [Vector2(-893, 489), Vector2(-962, 456), Vector2(-1024, 437), Vector2(-1082, 398),
		Vector2(-1140, 416), Vector2(-1180, 478), Vector2(-1201.0, 530.0), Vector2(-1241.9, 620.3),
		Vector2(-1268, 668), Vector2(-1306, 700), Vector2(-1336, 760), Vector2(-1386, 828)]
const TAGEBUCH := {"1": "gang_ritze", "2": "kanzel", "3": "wurzelloch", "4": "nische", "5": "rastplatz"}
const KRISTALLE := {"rauchquarz": Vector2(-872.2, 492.8), "bergkristall": Vector2(-1229, 590), "fluorit": Vector2(-1374, 838)}
const FOSSILIEN := {"ammonit": Vector2(-1345, 700), "seelilien": Vector2(-1290, 712)}
const AUSSICHT := {"gemsband_kanzel": Vector2(-1060, 380), "moosblock": Vector2(-1186, 452), "talschluss": Vector2(-1420, 760)}
# where to watch animals: id -> [x, z, animals]
# felsband: chamois, marmot, golden eagle, bearded vulture · lichtung: red deer hind with calf, fox · gumpe: dipper ·
# luchs: lynx (thermal picture only) · wiese: marmots, chamois with kids, bearded vulture, wolf · talende: mountain hare, stoat,
# alpine choughs, bat
const BEOBACHTUNG := {"felsband": Vector2(-1030.0, 440.0), "lichtung": Vector2(-1186.0, 452.0), "gumpe": Vector2(-1224.0, 579.0),
		"luchs": Vector2(-1222.0, 592.0), "wiese": Vector2(-1300.0, 715.0), "talende": Vector2(-1392.0, 830.0)}
# the white ibex: where it stands / walks (H6S moves it with kit_k6_welt.steinbock_*): id -> [x, z, yaw]
const STEINBOCK := {"felsband_vorsprung": [-1030.0, 446.0, 30.0], "gemsband_a": [-1060.0, 410.0, 250.0],
		"gemsband_b": [-1080.0, 402.0, 250.0], "waldrand": [-1196.0, 492.0, 20.0], "schlucht_oben": [-1236.0, 600.0, 200.0],
		"im_fall": [-1242.6, 619.5, 24.0], "ueber_fall": [-1246.0, 627.0, 200.0], "rastplatz": [-1330.0, 712.0, 90.0],
		"wand_fuss": [-1412.0, 870.0, 200.0], "wand_halb": [-1420.0, 880.0, 250.0], "wand_weg": [-1430.0, 888.0, 250.0]}

static var _hm := PackedFloat32Array()
static var _col := PackedColorArray()
static var _ax_len := PackedFloat32Array()
static var _gen_ms := 0
static var _noise: FastNoiseLite
static var _fine: FastNoiseLite


static func drin(x: float, z: float) -> bool:
	"""true = in the area of this height map (west of the Bergtal edge strip)"""
	return x >= X0 and x <= X1 and z >= Z0 and z <= Z1


static func im_tal(x: float, z: float) -> bool:
	"""true = in the hidden valley (west of the Bergtal map) - the map, minimap and «visited» never show it"""
	return (x < XB or z > -Bt.LO) and x >= X0 and x <= X1 and z >= Z0 and z <= Z1


static func bereit() -> bool:
	return not _hm.is_empty()


static func hoehe(x: float, z: float) -> float:
	"""the ground (valley y) - in this area from the own map, else bergtal.H (without the gorge: kit_k6_welt.boden)"""
	if _hm.is_empty() or not drin(x, z):
		return Bt.H_tal(x, z) if Bt._hm.size() > 0 else 0.0
	var fx := clampf((x - X0) / STEP, 0.0, NX - 1.001)
	var fz := clampf((z - Z0) / STEP, 0.0, NZ - 1.001)
	var i := mini(int(fx), NX - 2)
	var j := mini(int(fz), NZ - 2)
	var u := fx - i
	var v := fz - j
	var k := j * NX + i
	return lerpf(lerpf(_hm[k], _hm[k + 1], u), lerpf(_hm[k + NX], _hm[k + NX + 1], u), v)


static func abschnitt_bei(x: float, z: float) -> String:
	"""the section nearest to the point (along the way), "" outside the valley strip"""
	if not drin(x, z) and Vector2(x, z).distance_to(WEG[0]) > 40.0:
		return ""
	var best := ""
	var bd := INF
	for a in ABSCHNITTE:
		var v: Vector2 = a["von"]
		var b: Vector2 = a["bis"]
		var ab := b - v
		var t := clampf((Vector2(x, z) - v).dot(ab) / maxf(ab.length_squared(), 1.0), 0.0, 1.0)
		var dd := Vector2(x, z).distance_to(v + ab * t)
		if dd < bd:
			bd = dd
			best = str(a["id"])
	return best


static func anker_xz(id: String) -> Vector2:
	if ALIAS.has(id):
		id = ALIAS[id]
	if ANKER.has(id):
		return Vector2(float(ANKER[id][0]), float(ANKER[id][1]))
	if STEINBOCK.has(id):
		return Vector2(float(STEINBOCK[id][0]), float(STEINBOCK[id][1]))
	if id.begins_with("steinmannli_") and id.trim_prefix("steinmannli_").is_valid_int():
		var n := int(id.trim_prefix("steinmannli_"))
		if n >= 1 and n <= STEINMANNLI.size():
			return STEINMANNLI[n - 1]
	return Vector2.INF


static func weg_genau() -> PackedVector2Array:
	"""the whole way (valley x, z) as one walks it: WEG, in the gorge WEG_SCHLUCHT"""
	var out := PackedVector2Array()
	var drin_g := false
	for p in WEG:
		var sq := schlucht_sq(p)
		if sq.x > 1.0 and sq.x < 149.0 and absf(sq.y) < 5.0:
			if not drin_g:
				drin_g = true
				for w in WEG_SCHLUCHT:
					out.append(schlucht_tal(float(w[0]), float(w[1])))
			continue
		out.append(p)
	return out


static func gang_tq(p: Vector2) -> Vector2:
	"""(t 0 … 1 along the passage, q across in m, + = to the right going west)"""
	var ab := GANG_B - GANG_A
	var l := ab.length()
	var o := p - GANG_A
	var d := ab / l
	return Vector2(o.dot(d) / l, o.dot(Vector2(-d.y, d.x)))


static func gang_form(t: float) -> Vector2:
	"""(width, height) of the passage at t"""
	var f: Array = GANG_FORM
	t = clampf(t, 0.0, 1.0)
	for i in range(f.size() - 1):
		if t <= float(f[i + 1][0]):
			var u := (t - float(f[i][0])) / maxf(float(f[i + 1][0]) - float(f[i][0]), 0.001)
			return Vector2(lerpf(float(f[i][1]), float(f[i + 1][1]), u), lerpf(float(f[i][2]), float(f[i + 1][2]), u))
	return Vector2(float(f[-1][1]), float(f[-1][2]))


static func gang_boden_y(t: float) -> float:
	"""the floor of the passage (valley y): from the chamber down to the ground at the cleft"""
	var y1 := Bt.H_tal(GANG_B.x, GANG_B.y) + 0.05
	return lerpf(GANG_Y0, y1, smoothstep(0.0, 1.0, clampf(t, 0.0, 1.0)))


static func gang_boden(x: float, z: float):
	"""floor of the passage at x, z (valley y), null outside"""
	var tq := gang_tq(Vector2(x, z))
	if tq.x < 0.0 or tq.x > 1.0:
		return null
	if absf(tq.y) > gang_form(tq.x).x * 0.5 + 0.35:
		return null
	return gang_boden_y(tq.x)


static func kammer_k(x: float, z: float) -> float:
	"""0 … 1: how much the flat floor of the chamber counts here"""
	var d := Vector2(x, z).distance_to(KAMMER_PLATZ[0])
	return 1.0 - smoothstep(float(KAMMER_PLATZ[1]), float(KAMMER_PLATZ[2]), d)


static func gang_decke(x: float, z: float) -> float:
	"""the ceiling of the passage over x, z (valley y), INF outside (the kit camera: kit_abenteuer.decke_bei)"""
	var tq := gang_tq(Vector2(x, z))
	if tq.x < 0.0 or tq.x > 1.0 or absf(tq.y) > gang_form(tq.x).x * 0.5 + 0.35:
		return INF
	return gang_boden_y(tq.x) + gang_form(tq.x).y


static func schlucht_tal(sv: float, qv: float) -> Vector2:
	"""[s, q] of the gorge -> valley x, z"""
	var d: Vector2 = (SCHLUCHT["achse"] as Vector2).normalized()
	return (SCHLUCHT["mitte"] as Vector2) + d * sv + Vector2(-d.y, d.x) * qv


static func schlucht_sq(p: Vector2) -> Vector2:
	var d: Vector2 = (SCHLUCHT["achse"] as Vector2).normalized()
	var o := p - (SCHLUCHT["mitte"] as Vector2)
	return Vector2(o.dot(d), o.dot(Vector2(-d.y, d.x)))


# =======================================================================================================================
# the shape
# =======================================================================================================================
static func _smin(a: float, b: float, k: float) -> float:
	var hh := clampf(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
	return lerpf(b, a, hh) - k * hh * (1.0 - hh)


static func _achse(p: Vector2) -> Array:
	"""[s along the axis, signed distance across it (+ = east of the stream), floor height, floor half width, east slope,
	west factor, distance behind the start] - every value blended over the near segments (no jumps where the nearest
	segment changes: far from the stream two segments are almost equally near)"""
	var n := ACHSE.size() - 1
	var ds := PackedFloat32Array()
	ds.resize(n)
	var tcs := PackedFloat32Array()
	tcs.resize(n)
	var dmin := INF
	for i in range(n):
		var a: Vector2 = ACHSE[i][0]
		var ab: Vector2 = (ACHSE[i + 1][0] as Vector2) - a
		var tc := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		var dd := p.distance_to(a + ab * tc)
		ds[i] = dd
		tcs[i] = tc
		dmin = minf(dmin, dd)
	var res := [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
	var wsum := 0.0
	var band := 6.0 + dmin * 0.25
	for i in range(n):
		var w := exp(-(ds[i] - dmin) / band)
		if w < 0.002:
			continue
		var a: Vector2 = ACHSE[i][0]
		var b: Vector2 = ACHSE[i + 1][0]
		var l := a.distance_to(b)
		var dir := (b - a) / l
		var tc := tcs[i]
		var q := a + (b - a) * tc
		var side := (p - q).dot(Vector2(-dir.y, dir.x))
		if tc <= 0.0 or tc >= 1.0:                            # beyond a corner: across it, smoothly towards the distance
			side = clampf(side / (0.35 * ds[i] + 1.0), -1.0, 1.0) * ds[i]
		var n0: Array = ACHSE[i]
		var n1: Array = ACHSE[i + 1]
		wsum += w
		res[0] += (_ax_len[i] + tc * l) * w
		res[1] += side * w
		res[2] += lerpf(float(n0[1]), float(n1[1]), tc) * w
		res[3] += lerpf(float(n0[2]), float(n1[2]), tc) * w
		res[4] += lerpf(float(n0[3]), float(n1[3]), tc) * w
		res[5] += lerpf(float(n0[4]), float(n1[4]), tc) * w
	for k in range(6):
		res[k] /= wsum
	var a0: Vector2 = ACHSE[0][0]                              # behind the start (the cirque): from the first segment only
	var ab0: Vector2 = (ACHSE[1][0] as Vector2) - a0
	res[6] = maxf(0.0, -(p - a0).dot(ab0.normalized()))
	return res


static func _bt(x: float, z: float) -> float:
	"""the Bergtal ground (its own map, x clamped to its edge)"""
	return Bt.H_tal(maxf(x, XB), z)


static func _apron(x: float, z: float) -> float:
	"""the coarse land round the Bergtal exactly as bergtal._apron draws it (64 m, the same triangles)"""
	var lo := -3008.0
	var st := 64.0
	var fx := (x - lo) / st
	var fz := (z - lo) / st
	var i := int(floor(fx))
	var j := int(floor(fz))
	var u := fx - i
	var v := fz - j
	var A := _apron_pt(i, j)
	var B := _apron_pt(i + 1, j)
	var C := _apron_pt(i, j + 1)
	if u + v <= 1.0:
		return A + u * (B - A) + v * (C - A)
	var D := _apron_pt(i + 1, j + 1)
	return D + (1.0 - u) * (C - D) + (1.0 - v) * (B - D)


static func _apron_pt(i: int, j: int) -> float:
	var x := -3008.0 + i * 64.0
	var z := -3008.0 + j * 64.0
	if maxf(absf(x), absf(z)) < -Bt.LO + 40.0:
		return Bt.H_tal(x, z) - 4.0
	return Bt._base(x, z)


static func _entwurf(x: float, z: float) -> float:
	"""the designed valley (without the edges)"""
	var p := Vector2(x, z)
	var a := _achse(p)
	var F: float = a[2]
	var fw: float = a[3]
	var ko: float = a[4]
	var kw: float = a[5]
	var d: float = a[1]
	var nz: float = _noise.get_noise_2d(x, z)
	var h: float
	if d >= 0.0:
		var u := maxf(0.0, d - fw)
		h = F + ko * u + 0.0009 * u * u + nz * (2.0 + u * 0.05)
		# the cap to the east: the Bergtal plateau; south of the entrance a ridge in front of it (the valley stays hidden)
		var rid := 300.0 * smoothstep(560.0, 680.0, z) * smoothstep(XB + 10.0, XB - 160.0, x)
		rid += 120.0 * smoothstep(380.0, 240.0, z) * smoothstep(XB + 10.0, XB - 160.0, x)   # north: a low ridge as well
		h = _smin(h, _bt(x, z) + rid, 18.0)
	else:
		var u := maxf(0.0, -d - fw)
		var r := absf(_noise.get_noise_2d(x * 1.7 + 300.0, z * 1.7))
		h = F + 0.3 * u * kw + 430.0 * kw * pow(smoothstep(25.0, 320.0, u), 1.5) + nz * (2.0 + u * 0.08) + r * r * u * 0.25
	if absf(d) < fw:                                     # the floor: a little hollow to the stream
		h += 1.2 * pow(absf(d) / maxf(fw, 1.0), 2.0) - 1.2
	# the cirque at the end (south): steep walls, a notch to the south-west (the Riedspitz behind it)
	var kd := p.distance_to(KESSEL)
	var hinter: float = a[6]
	var kessel := 679.0 + 0.6 * hinter + 470.0 * pow(smoothstep(25.0, 260.0, hinter), 1.3)
	if hinter > 0.0:
		h = maxf(h, kessel + nz * (3.0 + hinter * 0.06))
	var az := fposmod(rad_to_deg(atan2(x - KESSEL.x, -(z - KESSEL.y))), 360.0)
	var da := absf(wrapf(az - RIED_AZ, -180.0, 180.0))
	if kd > 70.0 and da < 90.0:                              # a V-shaped notch: sides at most 1.1 steep
		var quer := kd * sin(deg_to_rad(da))
		var kerbe := 690.0 + tan(deg_to_rad(5.0)) * (kd - 70.0) + 1.1 * maxf(0.0, quer - 25.0)
		h = lerpf(h, minf(h, kerbe), smoothstep(70.0, 110.0, kd))
	# towards the outer edges (the apron): behind the ridges the ground falls with at most 1.6 (no wall at the edge)
	h = _smin(h, _apron(x, z) + 1.6 * _rand_abstand(x, z), 25.0)
	return h


static func _weg_sd(p: Vector2) -> Vector3:
	"""(distance to the way, index of the segment, t)"""
	var best := Vector3(INF, 0, 0)
	for i in range(WEG.size() - 1):
		var a: Vector2 = WEG[i]
		var b: Vector2 = WEG[i + 1]
		var ab := b - a
		var t := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
		var dd := p.distance_to(a + ab * t)
		if dd < best.x:
			best = Vector3(dd, i, t)
	return best


static func _im_bergtal(x: float, z: float) -> bool:
	return x >= XB and z <= -Bt.LO


static func _rand_abstand(x: float, z: float) -> float:
	"""distance to the edges where the apron is the neighbour"""
	var e := minf(x - X0, minf(Z1 - z, z - Z0))      # (north of the strip the apron is H − 4 as well: the same rule)
	if z > -Bt.LO:
		e = minf(e, X1 - x)
	return maxf(e, 0.0)


static func _mischung(x: float, z: float) -> float:
	"""0 = exactly the neighbour (Bergtal / apron), 1 = the designed valley"""
	var w := 1.0
	if x > MISCH[1]:
		w = smoothstep(MISCH[0], MISCH[1], x)
	var lk: Array = Bt.LAKE4                                  # the secret lake behind the west ridge stays as it is
	w *= smoothstep(48.0, 80.0, Vector2(x, z).distance_to(lk[0]))
	var e := minf(minf(z - Z0, Z1 - z), minf(x - X0, X1 - x))
	w *= smoothstep(0.0, RAND, e)
	return w


static func _rand_wert(x: float, z: float) -> float:
	"""the value at the edge: Bergtal inside its map, else the apron"""
	if _im_bergtal(x, z):
		return Bt.H_tal(x, z)
	return _apron(x, z)


static func generate() -> void:
	"""the height map and the colours - once per program run (about 1–2 s), then kept"""
	if not _hm.is_empty():
		return
	if Bt._hm.is_empty():
		Bt.generate()
	var t0 := Time.get_ticks_msec()
	_noise = FastNoiseLite.new()
	_noise.seed = 6066
	_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_noise.frequency = 1.0 / 160.0
	_noise.fractal_octaves = 4
	_fine = FastNoiseLite.new()
	_fine.seed = 61
	_fine.frequency = 1.0 / 30.0
	_fine.fractal_octaves = 2
	_ax_len = PackedFloat32Array()
	var acc := 0.0
	for i in range(ACHSE.size()):
		_ax_len.append(acc)
		if i < ACHSE.size() - 1:
			acc += (ACHSE[i][0] as Vector2).distance_to(ACHSE[i + 1][0])
	# 1) the design every 8 m, bilinear to 4 m + fine bumps (only where the valley is designed)
	var n8x := (NX + 1) / 2 + 1
	var n8z := (NZ + 1) / 2 + 1
	var coarse := PackedFloat32Array()
	coarse.resize(n8x * n8z)
	for j in range(n8z):
		for i in range(n8x):
			var x := X0 + i * 8.0
			var z := Z0 + j * 8.0
			coarse[j * n8x + i] = _entwurf(minf(x, X1), minf(z, Z1))
	_hm.resize(NX * NZ)
	for j in range(NZ):
		var z := Z0 + j * STEP
		var j0 := j / 2
		var fj := (j - j0 * 2) * 0.5
		for i in range(NX):
			var x := X0 + i * STEP
			var i0 := i / 2
			var fi := (i - i0 * 2) * 0.5
			var a := lerpf(coarse[j0 * n8x + i0], coarse[j0 * n8x + i0 + 1], fi)
			var b := lerpf(coarse[(j0 + 1) * n8x + i0], coarse[(j0 + 1) * n8x + i0 + 1], fi)
			var h := lerpf(a, b, fj) + _fine.get_noise_2d(x, z) * 1.4
			_hm[j * NX + i] = h
	# 2) the features: the way (a bench), the lakes, the stream bed, flat places
	_weg_bank()
	_see(SEELI, 2.2)
	_see(TUEMPEL, 0.8)
	_bachbett()
	_kalkwand_fels()
	for id in ["kanzel", "gemsband_kanzel", "rastplatz", "zeichen_stand", "moosblock", "skizze_ort"]:
		_flach(anker_xz(id), 4.0 if id != "rastplatz" else 6.0)
	# 3) the edges: exactly the neighbours
	for j in range(NZ):
		var z := Z0 + j * STEP
		for i in range(NX):
			var x := X0 + i * STEP
			var w := _mischung(x, z)
			if w < 1.0:
				_hm[j * NX + i] = lerpf(_rand_wert(x, z), _hm[j * NX + i], w)
	_farben()
	_gen_ms = Time.get_ticks_msec() - t0


static func _weg_bank() -> void:
	"""the way as a walkable bench: along it the height of the ground smoothed (no steps), across it flat"""
	var pts := Bt.dense(WEG, 2.0)
	var hs := PackedFloat32Array()
	for q in pts:
		hs.append(hoehe(q.x, q.y))
	for _r in range(6):                                       # smoothed along the way (≈ 25 m)
		var h2 := hs.duplicate()
		for k in range(1, hs.size() - 1):
			h2[k] = (hs[maxi(k - 3, 0)] + hs[k - 1] * 2.0 + hs[k] * 2.0 + hs[k + 1] * 2.0 + hs[mini(k + 3, hs.size() - 1)]) / 8.0
		hs = h2
	var neu := _hm.duplicate()
	var wsum := PackedFloat32Array()
	wsum.resize(_hm.size())
	var hsum := PackedFloat32Array()
	hsum.resize(_hm.size())
	for k in range(pts.size()):
		var q: Vector2 = pts[k]
		var sq := schlucht_sq(q)
		if sq.x > 2.0 and sq.x < 148.0:
			continue                                          # in the gorge: its own floor
		var br := 2.5 if q.x > -1095.0 else WEG_BREITE
		var r := br + 5.0
		var i0 := maxi(0, int((q.x - r - X0) / STEP))
		var i1 := mini(NX - 1, int((q.x + r - X0) / STEP) + 1)
		var j0 := maxi(0, int((q.y - r - Z0) / STEP))
		var j1 := mini(NZ - 1, int((q.y + r - Z0) / STEP) + 1)
		for j in range(j0, j1 + 1):
			for i in range(i0, i1 + 1):
				var dd := Vector2(X0 + i * STEP, Z0 + j * STEP).distance_to(q)
				var w := 1.0 - smoothstep(br, br + 4.0, dd)
				if w <= 0.0:
					continue
				var kk := j * NX + i
				if w > wsum[kk]:
					wsum[kk] = w
					hsum[kk] = hs[k]
	for kk in range(_hm.size()):
		if wsum[kk] > 0.0:
			neu[kk] = lerpf(_hm[kk], hsum[kk], wsum[kk])
	_hm = neu


const WAND_HOCH := 32.0                                  # the rock face of the new sign (the Kalkwand is set into it)
static var _wand_fuss := NAN


static func wand_rahmen() -> Array:
	"""[foot point (valley x, z), facing (unit Vector2), along the wall (unit), foot height]"""
	var zw := anker_xz("zeichen_wand")
	var yaw := deg_to_rad(float(ANKER["zeichen_wand"][2]))
	var n := Vector2(sin(yaw), -cos(yaw))
	return [zw, n, Vector2(-n.y, n.x), _wand_fuss if not is_nan(_wand_fuss) else hoehe(zw.x, zw.y)]


static func _kalkwand_fels() -> void:
	"""a real rock face at the end of the valley: behind the wall line the ground rises by WAND_HOCH within 3 m"""
	var r := wand_rahmen()
	var c: Vector2 = r[0]
	var n: Vector2 = r[1]
	var la: Vector2 = r[2]
	var fuss: float = r[3]
	_wand_fuss = fuss
	for j in range(maxi(0, int((c.y - 50.0 - Z0) / STEP)), mini(NZ, int((c.y + 50.0 - Z0) / STEP) + 2)):
		for i in range(maxi(0, int((c.x - 50.0 - X0) / STEP)), mini(NX, int((c.x + 50.0 - X0) / STEP) + 2)):
			var p := Vector2(X0 + i * STEP, Z0 + j * STEP) - c
			var beh := -p.dot(n)
			var lat := absf(p.dot(la))
			if beh < -3.0 or beh > 45.0 or lat > 22.0:
				continue
			var ziel := fuss + WAND_HOCH * smoothstep(-1.0, 3.0, beh) + 0.4 * maxf(beh - 3.0, 0.0)
			var w := 1.0 - smoothstep(13.0, 22.0, lat)
			var k := j * NX + i
			_hm[k] = maxf(_hm[k], lerpf(_hm[k], ziel, w))


static func _see(lk: Array, tiefe: float) -> void:
	var c: Vector2 = lk[0]
	var r := maxf(float(lk[1]), float(lk[2])) + 12.0
	var lo := INF
	for k in range(24):                                       # the level: the lowest point of the shore
		var a := TAU * k / 24.0
		var q := Vector2(cos(a) * float(lk[1]), sin(a) * float(lk[2])).rotated(float(lk[3])) + c
		lo = minf(lo, hoehe(q.x, q.y))
	for j in range(maxi(0, int((c.y - r - Z0) / STEP)), mini(NZ, int((c.y + r - Z0) / STEP) + 2)):
		for i in range(maxi(0, int((c.x - r - X0) / STEP)), mini(NX, int((c.x + r - X0) / STEP) + 2)):
			var p := Vector2(X0 + i * STEP, Z0 + j * STEP)
			var e := Bt._ell(p, lk)
			if e < 1.25:
				var bed := lo - tiefe * (1.0 - smoothstep(0.0, 1.0, e))
				var k := j * NX + i
				_hm[k] = minf(_hm[k], lerpf(bed, lo + 0.4, smoothstep(0.85, 1.25, e)))


static func see_spiegel(lk: Array) -> float:
	var c: Vector2 = lk[0]
	var lo := INF
	for k in range(24):
		var a := TAU * k / 24.0
		var q := Vector2(cos(a) * float(lk[1]) * 1.1, sin(a) * float(lk[2]) * 1.1).rotated(float(lk[3])) + c
		lo = minf(lo, hoehe(q.x, q.y))
	return lo - 0.25


static func _bachbett() -> void:
	"""the stream outside the gorge: a shallow bed (1 m) along the axis"""
	var pts := bach_punkte()
	for q in pts:
		var sq := schlucht_sq(q)
		if sq.x > -4.0 and sq.x < 150.0 and absf(sq.y) < 30.0:
			continue
		for j in range(maxi(0, int((q.y - 6.0 - Z0) / STEP)), mini(NZ, int((q.y + 6.0 - Z0) / STEP) + 2)):
			for i in range(maxi(0, int((q.x - 6.0 - X0) / STEP)), mini(NX, int((q.x + 6.0 - X0) / STEP) + 2)):
				var dd := Vector2(X0 + i * STEP, Z0 + j * STEP).distance_to(q)
				if dd < 5.0:
					_hm[j * NX + i] -= 1.0 * (1.0 - smoothstep(1.5, 5.0, dd)) * 0.35     # (applied by several points)


static func bach_punkte() -> PackedVector2Array:
	"""the stream from the little lake to the north (every 3 m), meandering in the meadow"""
	var raw := []
	for n in ACHSE:
		raw.append(n[0])
	var pts := Bt.dense(raw, 3.0)
	var out := PackedVector2Array()
	var s := 0.0
	for k in range(pts.size()):
		var q: Vector2 = pts[k]
		if k > 0:
			s += pts[k].distance_to(pts[k - 1])
		var d := (pts[mini(k + 1, pts.size() - 1)] - pts[maxi(k - 1, 0)]).normalized()
		var mea := 0.0
		if q.y > 650.0 and q.y < 800.0:                        # the meadow: the stream meanders
			mea = 9.0 * sin(s / 23.0) * smoothstep(650.0, 680.0, q.y) * smoothstep(800.0, 770.0, q.y)
		out.append(q + Vector2(-d.y, d.x) * mea)
	return out


static func _flach(c: Vector2, r: float) -> void:
	var h := hoehe(c.x, c.y)
	for j in range(maxi(0, int((c.y - r - 6.0 - Z0) / STEP)), mini(NZ, int((c.y + r + 6.0 - Z0) / STEP) + 2)):
		for i in range(maxi(0, int((c.x - r - 6.0 - X0) / STEP)), mini(NX, int((c.x + r + 6.0 - X0) / STEP) + 2)):
			var dd := Vector2(X0 + i * STEP, Z0 + j * STEP).distance_to(c)
			var w := 1.0 - smoothstep(r, r + 6.0, dd)
			var k := j * NX + i
			_hm[k] = lerpf(_hm[k], h, w)


# =======================================================================================================================
# colours (vertex colours for bergtal_boden.gdshader: rgb sRGB, alpha = rock may show)
# =======================================================================================================================
const C_MOOS := Color(0.2, 0.27, 0.11)
const C_WALD := Color(0.24, 0.25, 0.13)
const C_WIESE := Color(0.36, 0.5, 0.17)
const C_BLUMEN := Color(0.46, 0.52, 0.22)
const C_ALP := Color(0.48, 0.52, 0.25)
const C_KALK := Color(0.68, 0.67, 0.62)
const C_KIES := Color(0.55, 0.52, 0.46)


static func wald_k(x: float, z: float) -> float:
	"""0 … 1: forest (the old arolla pines and larches) - below the tree line on the east foot and the lower valley"""
	if not drin(x, z):
		return 0.0
	var h := hoehe(x, z)
	var k := smoothstep(650.0, 605.0, h)
	var sq := schlucht_sq(Vector2(x, z))
	if sq.x > 0.0 and sq.x < 152.0 and absf(sq.y) < 30.0:
		k *= 0.25                                              # in the gorge set: only at the rim
	k *= smoothstep(640.0, 600.0, z)                           # not on the meadow
	k *= 0.65 + 0.35 * _noise.get_noise_2d(x * 3.0, z * 3.0)
	return clampf(k, 0.0, 1.0)


static func steil(x: float, z: float) -> float:
	var gx := (hoehe(x + 2.0, z) - hoehe(x - 2.0, z)) / 4.0
	var gz := (hoehe(x, z + 2.0) - hoehe(x, z - 2.0)) / 4.0
	return rad_to_deg(atan(Vector2(gx, gz).length()))


static func _farben() -> void:
	_col.resize(NX * NZ)
	for j in range(NZ):
		var z := Z0 + j * STEP
		for i in range(NX):
			var x := X0 + i * STEP
			var h := _hm[j * NX + i]
			var sl := steil(x, z)
			var c := C_ALP.lerp(C_WIESE, smoothstep(700.0, 655.0, h))
			if z > 640.0 and z < 800.0 and h < 665.0:          # the meadow: flowers
				c = c.lerp(C_BLUMEN, 0.4 + 0.4 * _fine.get_noise_2d(x * 2.0, z * 2.0))
			var wk := wald_k(x, z)
			c = c.lerp(C_WALD.lerp(C_MOOS, 0.5 + 0.5 * _fine.get_noise_2d(x, z)), smoothstep(0.1, 0.5, wk))
			c = c.lerp(C_KALK, smoothstep(760.0, 900.0, h) * 0.8)
			if z > 790.0:                                       # block scree in the cirque
				c = c.lerp(C_KALK, smoothstep(790.0, 830.0, z) * 0.55 * smoothstep(675.0, 700.0, h))
			var e := Bt._ell(Vector2(x, z), SEELI)
			if e < 1.4:
				c = c.lerp(C_KIES, smoothstep(1.4, 1.0, e))
			c.a = smoothstep(34.0, 48.0, sl)                    # steep: rock
			if x >= MISCH[1]:                                    # towards the Bergtal: its colours
				var w := _mischung(x, z)
				c = Bt.col_at(clampi(int(round((x - Bt.LO) / Bt.STEP)), 0, Bt.N - 1), clampi(int(round((z - Bt.LO) / Bt.STEP)), 0, Bt.N - 1)).lerp(c, w)
			_col[j * NX + i] = c


static func col_at(i: int, j: int) -> Color:
	return _col[clampi(j, 0, NZ - 1) * NX + clampi(i, 0, NX - 1)]


# =======================================================================================================================
# meshes: chunks of 128 m, near (4 m) and far (16 m), with a curtain at the edges (no cracks to the other detail)
# =======================================================================================================================
static var _chunks := {}
const NCX := 9                      # 1152 / 128
const NCZ := 10                     # 1216 / 128 → 9.5


static func chunk_mesh(ci: int, cj: int, step_i: int) -> ArrayMesh:
	var key := "%d,%d,%d" % [ci, cj, step_i]
	if _chunks.has(key):
		return _chunks[key]
	var per := int(CHUNK / STEP)
	var i_a := ci * per
	var j_a := cj * per
	var i_b := mini(i_a + per, NX - 1)
	var j_b := mini(j_a + per, NZ - 1)
	var ii := []
	var i := i_a
	while i < i_b:
		ii.append(i)
		i += step_i
	ii.append(i_b)
	var jj := []
	var j := j_a
	while j < j_b:
		jj.append(j)
		j += step_i
	jj.append(j_b)
	var na := ii.size()
	var nb := jj.size()
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	for b in range(nb):
		for a in range(na):
			var gi: int = ii[a]
			var gj: int = jj[b]
			var k := gj * NX + gi
			var hx := _hm[gj * NX + mini(gi + 1, NX - 1)] - _hm[gj * NX + maxi(gi - 1, 0)]
			var hz := _hm[mini(gj + 1, NZ - 1) * NX + gi] - _hm[maxi(gj - 1, 0) * NX + gi]
			verts.append(Vector3(X0 + gi * STEP, _hm[k], Z0 + gj * STEP))
			norms.append(Vector3(-hx, 2.0 * STEP, -hz).normalized())
			cols.append(_col[k])
	var idx := PackedInt32Array()
	for b in range(nb - 1):
		for a in range(na - 1):
			var q := b * na + a
			idx.append_array([q, q + 1, q + na, q + 1, q + na + 1, q + na])
	# curtains down from every edge (as deep as the ground changes there + 2 m), both sides drawn
	for e in range(4):
		var top := PackedInt32Array()
		var base := verts.size()
		var cnt := na if e < 2 else nb
		for t in range(cnt):
			var a := t if e < 2 else (0 if e == 2 else na - 1)
			var b := (0 if e == 0 else nb - 1) if e < 2 else t
			var k := b * na + a
			var gi: int = ii[a]
			var gj: int = jj[b]
			var lo := INF
			var hi := -INF
			for o in range(-4, 5):
				var hh := _hm[gj * NX + clampi(gi + o, 0, NX - 1)] if e < 2 else _hm[clampi(gj + o, 0, NZ - 1) * NX + gi]
				lo = minf(lo, hh)
				hi = maxf(hi, hh)
			top.append(k)
			verts.append(verts[k] - Vector3(0, hi - lo + 2.0, 0))
			norms.append(norms[k])
			cols.append(cols[k])
		for t in range(cnt - 1):
			var q0 := base + t
			idx.append_array([top[t], top[t + 1], q0, top[t + 1], q0 + 1, q0, top[t], q0, top[t + 1], top[t + 1], q0, q0 + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_chunks[key] = am
	return am


static func info() -> Dictionary:
	return {"gen_ms": _gen_ms, "punkte": _hm.size(), "nx": NX, "nz": NZ}
