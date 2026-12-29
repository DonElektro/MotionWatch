extends RefCounted
## Kapitel 8: das Gelände des Tals der Hirten – nur Rechnung, kein Bild (das baut kit_k8_welt.gd). Wie kit_k7_gelaende.gd: ein
## SCHLAUCH entlang eines Weges in Kacheln von 32 m; Kern ist D(x, z) = Abstand zur Felswand (> 0 im Tal). Neu gegenüber Kapitel 7:
##   * SCHLUCHTEN: quer durchs ganze Tal, reichen seitlich in den Fels; tiefe(p) = wie weit es hinuntergeht (im Boden schon abgezogen).
##     Stamm und Felsbrücke liegen darüber und gehören NICHT zum Boden (kit_k8_welt.teile, O.bruecke(i), O.stamm_y()).
##   * HOEHLEN: Stellen unter einem Dach; hoehle(p) = m hinter dem nächsten Mund (< 0 draussen), decke(x, z) = Höhe des Dachs
##   * mehrere Bäche (BAECHE, in Fliessrichtung), Nebenwege mit eigenem Pfad
## s = m ab Rastplatz entlang ACHSE (0 … laenge()), q = m nach rechts (vorwärts gesehen).

const K := 32                          # tile (m), 1-m cells
# the axis: [x, z, half width, floor (without the 9-m wall), height of the walls]
const ACHSE := [
	[-1226.0, 32.0, 14.0, 685.1, 18.3], [-1217.5, 22.0, 3.6, 685.1, 17.0], [-1212.0, 12.0, 1.9, 685.2, 17.0], [-1209.0, 2.0, 1.9, 685.3, 17.0],
	[-1213.0, -8.0, 1.9, 685.4, 17.0], [-1220.0, -18.0, 6.0, 685.5, 18.0], [-1222.0, -32.0, 8.5, 685.6, 20.0], [-1236.0, -44.0, 9.0, 685.9, 17.0],
	# 2 the walls of the herdsmen
	[-1252.0, -52.0, 10.0, 686.2, 15.0], [-1260.0, -68.0, 13.0, 686.5, 14.0], [-1252.0, -86.0, 12.0, 686.8, 17.0], [-1234.0, -92.0, 9.0, 687.1, 20.0],
	[-1218.0, -88.0, 8.5, 687.4, 17.0], [-1206.0, -98.0, 8.5, 687.8, 19.0], [-1208.0, -116.0, 8.5, 688.1, 15.0], [-1222.0, -126.0, 8.5, 688.9, 18.0],
	[-1224.0, -142.0, 8.5, 689.9, 16.0], [-1210.0, -152.0, 8.5, 691.2, 20.0], [-1195.0, -148.0, 9.0, 692.3, 17.0],
	# 3 the trunk over the gorge
	[-1185.0, -157.0, 9.0, 689.6, 18.0], [-1176.0, -166.0, 8.5, 689.5, 18.0], [-1165.0, -177.0, 8.5, 690.0, 16.0], [-1150.0, -183.0, 8.5, 690.4, 19.0],
	[-1138.0, -195.0, 9.0, 690.7, 15.0], [-1141.0, -212.0, 8.5, 691.0, 18.0], [-1157.0, -219.0, 8.5, 691.3, 20.0], [-1173.0, -212.0, 8.5, 691.5, 16.0],
	[-1187.0, -222.0, 8.5, 691.8, 19.0], [-1184.0, -240.0, 8.5, 692.1, 15.0], [-1194.0, -254.0, 9.5, 692.4, 18.0],
	# 4 the first fork: the axis is the way over the meadow
	[-1209.0, -262.0, 11.0, 692.6, 19.0], [-1225.0, -271.0, 12.0, 693.0, 15.0], [-1240.0, -286.0, 13.0, 693.3, 13.0], [-1240.0, -306.0, 14.5, 693.6, 13.0],
	[-1225.0, -320.0, 13.0, 693.9, 14.0], [-1216.0, -336.0, 10.0, 694.4, 17.0], [-1215.0, -352.0, 9.0, 694.9, 19.0], [-1201.0, -363.0, 9.0, 695.3, 17.0],
	[-1185.0, -356.0, 8.5, 695.7, 16.0], [-1170.0, -362.0, 10.0, 696.0, 18.0], [-1160.0, -376.0, 9.0, 696.4, 15.0], [-1144.0, -381.0, 8.5, 696.8, 18.0],
	[-1130.0, -374.0, 8.5, 697.1, 16.0], [-1117.0, -384.0, 9.0, 697.4, 19.0], [-1120.0, -402.0, 9.0, 697.8, 15.0],
	# 5 the scree
	[-1136.0, -411.0, 9.0, 698.0, 15.0], [-1149.0, -421.0, 8.5, 692.0, 17.0], [-1156.0, -438.0, 8.5, 687.8, 19.0], [-1169.0, -450.0, 8.5, 686.2, 18.0],
	[-1172.0, -467.0, 8.5, 684.7, 20.0], [-1182.0, -484.0, 9.5, 684.1, 18.0], [-1179.0, -500.0, 9.0, 684.0, 16.0], [-1191.0, -512.0, 9.0, 684.0, 19.0],
	[-1206.0, -508.0, 8.5, 684.0, 17.0], [-1216.0, -522.0, 9.0, 684.1, 20.0],
	# 6 Maggie on the ledge
	[-1206.0, -544.0, 14.0, 684.2, 21.0], [-1210.0, -560.0, 9.0, 684.4, 18.0], [-1198.0, -570.0, 9.0, 684.6, 16.0], [-1182.0, -564.0, 9.0, 684.7, 19.0],
	[-1170.0, -572.0, 8.5, 684.8, 17.0], [-1166.0, -588.0, 8.5, 685.0, 20.0], [-1150.0, -594.0, 8.5, 685.2, 18.0], [-1138.0, -584.0, 9.0, 685.4, 16.0],
	[-1124.0, -576.0, 9.0, 685.6, 19.0], [-1108.0, -580.0, 9.0, 685.7, 15.0],
	# 7 the second fork: the axis is the way along the stream
	[-1100.0, -594.0, 10.0, 685.8, 17.0], [-1107.0, -608.0, 8.0, 685.9, 19.0], [-1120.0, -618.0, 8.0, 686.0, 20.0], [-1122.0, -634.0, 8.0, 686.1, 17.0],
	[-1108.0, -644.0, 8.0, 686.3, 15.0], [-1106.0, -660.0, 8.0, 686.4, 19.0], [-1120.0, -670.0, 8.0, 686.5, 20.0], [-1120.0, -686.0, 8.5, 686.7, 16.0],
	[-1106.0, -694.0, 8.0, 686.8, 18.0], [-1104.0, -710.0, 8.0, 686.9, 16.0], [-1114.0, -722.0, 8.0, 687.0, 20.0], [-1107.0, -736.0, 8.5, 687.2, 18.0],
	[-1091.0, -740.0, 9.0, 687.3, 16.0], [-1078.0, -736.0, 10.0, 687.4, 17.0], [-1066.0, -742.0, 1.9, 687.5, 18.0], [-1057.0, -745.0, 2.0, 687.6, 18.0],
	[-1046.0, -742.0, 8.0, 687.7, 21.0], [-1033.0, -731.0, 9.0, 687.8, 23.0], [-1017.0, -730.0, 9.5, 687.9, 24.0],
	# 8 the wall with the holds (at x = -1000 the floor rises by 9 m: STUFEN)
	[-1002.0, -735.0, 9.0, 688.0, 23.0], [-990.0, -738.0, 9.0, 688.0, 15.0], [-978.0, -746.0, 9.0, 688.1, 16.0], [-971.0, -761.0, 9.0, 688.3, 19.0],
	[-956.0, -766.0, 9.0, 688.5, 17.0], [-944.0, -755.0, 9.0, 688.7, 20.0], [-930.0, -758.0, 10.0, 688.9, 16.0], [-924.0, -774.0, 9.0, 688.8, 18.0],
	[-936.0, -788.0, 9.0, 688.6, 15.0],
	# 9 the rock bridge
	[-936.0, -804.0, 9.5, 688.4, 15.0], [-924.5, -815.5, 10.0, 688.3, 14.0], [-912.0, -828.0, 10.0, 688.3, 14.0], [-899.5, -840.5, 10.0, 688.3, 15.0],
	[-889.0, -850.0, 9.0, 688.4, 18.0], [-875.0, -855.0, 9.0, 688.5, 17.0], [-862.0, -847.0, 9.0, 688.6, 19.0], [-858.0, -832.0, 9.0, 688.7, 16.0],
	[-844.0, -824.0, 8.5, 688.8, 18.0], [-830.0, -832.0, 8.5, 688.8, 20.0], [-815.0, -838.0, 9.0, 688.9, 17.0], [-801.0, -830.0, 9.0, 689.0, 16.0],
	[-797.0, -814.0, 9.0, 689.1, 18.0], [-783.0, -806.0, 9.5, 689.1, 17.0], [-769.0, -811.0, 10.0, 689.2, 18.0],
	# 10 the ancient cave
	[-758.0, -817.5, 8.0, 689.2, 20.0], [-749.0, -822.5, 3.4, 689.2, 20.0], [-739.0, -828.0, 6.0, 689.1, 18.0], [-728.0, -832.0, 10.5, 689.0, 18.0]]
const WIESE_C := Vector2(-1236.0, -300.0)
# side places: chains of [x, z, half width, floor above the valley floor there]
const NISCHEN := [
	[[-1217.0, -27.0, 4.5, 0.0], [-1210.0, -30.0, 3.4, 0.2], [-1201.0, -34.0, 6.5, 0.4]],                                         # 1 the hut
	[[-1201.0, -101.0, 4.0, 0.0], [-1192.0, -106.0, 2.9, 0.4], [-1182.0, -104.0, 7.0, 0.8]],                                      # 2 marmots
	[[-1156.0, -226.0, 4.0, 0.0], [-1152.0, -236.0, 2.4, -0.2], [-1146.0, -246.0, 2.6, -0.6], [-1150.0, -258.0, 6.5, -1.0]],       # 3 dripstones
	[[-1130.0, -366.0, 4.0, 0.0], [-1126.0, -357.0, 2.8, 0.3], [-1117.0, -351.0, 3.0, 0.7], [-1107.0, -357.0, 7.0, 1.0]],          # 4 the eyrie
	[[-1172.0, -502.0, 4.0, 0.0], [-1164.0, -507.0, 2.8, 0.2], [-1156.0, -514.0, 3.2, 0.3], [-1153.0, -525.0, 6.5, 0.3]],          # 5 salamanders
	[[-1126.0, -569.0, 4.0, 0.0], [-1122.0, -558.0, 2.3, 0.2], [-1114.0, -549.0, 2.6, 0.4], [-1116.0, -538.0, 5.5, 0.5]],          # 6 hands
	[[-926.0, -750.0, 4.5, 0.0], [-918.0, -743.0, 3.8, 0.1], [-909.0, -738.0, 4.0, 0.2], [-898.0, -739.0, 9.5, 0.2]]]              # 7 the rainbow
# second lanes: {id, zu: joins the axis again, p: [x, z, half width, floor over the line between the floors of both ends, walls]}
const SPUREN := [
	{"id": 1, "zu": true, "p": [[-1206.0, -263.0, 5.0, 0.0, 17.0], [-1195.0, -273.0, 3.6, 0.0, 17.0], [-1184.0, -286.0, 3.6, -0.5, 12.0], [-1190.0, -302.0, 7.0, -1.0, 12.0],
		[-1180.0, -316.0, 3.4, -1.0, 12.0], [-1167.0, -323.0, 5.0, -0.8, 12.0], [-1159.0, -336.0, 3.2, -0.4, 12.0], [-1163.0, -349.0, 3.8, 0.0, 16.0], [-1170.0, -362.0, 5.0, 0.0, 17.0]]},
	{"id": 2, "zu": true, "p": [[-1100.0, -594.0, 5.0, 0.0, 16.0], [-1088.0, -604.0, 4.6, 0.7, 15.0], [-1080.0, -618.0, 4.4, 1.9, 14.0], [-1085.0, -634.0, 4.6, 3.0, 13.0],
		[-1075.0, -650.0, 4.2, 3.3, 15.0], [-1080.0, -666.0, 4.8, 3.0, 14.0], [-1070.0, -682.0, 4.4, 3.0, 13.0], [-1078.0, -698.0, 4.6, 2.6, 15.0], [-1068.0, -715.0, 4.4, 1.0, 16.0],
		[-1078.0, -736.0, 5.0, 0.0, 16.0]]},
	{"id": 3, "zu": false, "p": [[-1106.0, -694.0, 4.0, 0.0, 15.0], [-1095.0, -692.0, 2.9, 0.4, 14.0], [-1087.0, -695.0, 2.9, 1.7, 14.0], [-1078.0, -698.0, 4.0, 2.9, 14.0]]},
	{"id": 4, "zu": false, "p": [[-1226.0, 32.0, 10.0, 0.0, 18.0], [-1240.0, 50.0, 10.0, -0.2, 20.0], [-1253.0, 60.0, 8.5, -0.4, 19.0], [-1262.0, 74.0, 7.0, -0.5, 16.0]]}]   # where one came from
# steps in the rock across a lane: [name, lane, x, z, direction x, z, height]
const STUFEN := [["griffe", 0, -1000.0, -735.0, 1.0, 0.0, 9.0]]
# gorges across the valley: [middle x, z, direction of the way x, z, half width, depth, how far to the sides, width of the arms]
const SCHLUCHTEN := [[-1176.0, -166.0, 0.7071, -0.7071, 4.5, 8.0, 26.0, 3.1], [-912.0, -828.0, 0.7071, -0.7071, 17.0, 22.0, 46.0, 12.5]]
# ledges to climb by: [x0, z0, x1, z1, top (absolute)] - Maggie's ledge
const ABSAETZE := [[-1199.5, -541.5, -1186.0, -535.5, 685.6], [-1197.5, -541.5, -1186.0, -535.5, 687.2], [-1195.5, -556.5, -1186.0, -535.5, 688.8]]
# a low ridge between two lanes: [x, z, r, top (absolute)]
const FENSTER := [[-1094.0, -641.0, 9.0, 690.0]]
# natural slabs over a stream: [x, z, r]
const PLATTEN := [[-927.5, -755.0, 1.9]]
# hollows for still pools: [x, z, r, depth]
const BECKEN := [[-1151.5, -524.5, 2.8, 0.7], [-895.0, -734.0, 3.0, 0.9]]
# passages the game may close (G.sperren[name] = true → nobody gets through): [x, z, r]
const SPERREN := {"ritz_tor": [-1064.5, -742.6, 1.9]}
# rock noses and free blocks: [x, z, r]
const NASEN := [[-1243.0, -56.0, 3.6], [-1229.0, -293.0, 2.4], [-1021.0, -741.0, 3.2], [-776.0, -816.0, 3.0]]
# where the trail runs in the middle: [x, z, r]
const PFAD_MITTE := [[-1176.0, -166.0, 13.0], [-912.0, -828.0, 26.0], [-1000.0, -735.0, 9.0], [-1066.0, -742.0, 12.0], [-1226.0, 32.0, 14.0]]
# under a roof: {name, p: from the mouth inwards, r: how far to the sides, zu: closed at its end}
const HOEHLEN := [
	{"name": "gabel1", "p": [[-1196.0, -272.0], [-1184.0, -286.0], [-1190.0, -302.0], [-1180.0, -316.0], [-1167.0, -323.0], [-1159.0, -336.0], [-1161.5, -346.0]], "r": 12.0, "zu": false},
	{"name": "nische3", "p": [[-1153.5, -232.0], [-1146.0, -246.0], [-1150.0, -258.0]], "r": 11.0, "zu": true},
	{"name": "nische6", "p": [[-1123.5, -562.5], [-1114.0, -549.0], [-1116.0, -538.0]], "r": 10.0, "zu": true},
	{"name": "hoehle", "p": [[-751.0, -821.3], [-739.0, -828.0], [-728.0, -832.0]], "r": 15.0, "zu": true}]
const LICHTLOCH := [-729.0, -831.0, 2.4]      # the hole in the roof of the last cave: [x, z, r]
# the streams, each in the direction of its flow: ["a", x, z, q, half width] = q m beside the axis near (x, z) or ["xz", x, z, half width]
const BAECHE := [
	[["a", -1195.0, -148.0, -13, 1.2], ["a", -1210.0, -152.0, -4.3, 1.35], ["a", -1224.0, -142.0, -4.3, 1.35], ["a", -1222.0, -126.0, -4.3, 1.35], ["a", -1208.0, -116.0, -4.3, 1.35], ["a", -1206.0, -98.0, -4.3, 1.35],
		["a", -1218.0, -88.0, -6, 1.35], ["a", -1230.0, -91.0, -15.0, 1.2]],
	[["a", -1120.0, -402.0, -13, 1.2], ["a", -1117.0, -384.0, -4.3, 1.35], ["a", -1130.0, -374.0, -4.3, 1.35], ["a", -1144.0, -381.0, -4.3, 1.35], ["a", -1160.0, -376.0, -4.3, 1.35], ["a", -1170.0, -362.0, -4.3, 1.35],
		["a", -1185.0, -356.0, -4.3, 1.35], ["a", -1201.0, -363.0, -4.3, 1.35], ["a", -1215.0, -352.0, -4.3, 1.35], ["a", -1216.0, -336.0, -4.3, 1.35], ["a", -1225.0, -320.0, -7.5, 1.6], ["a", -1240.0, -306.0, -8.5, 2.1],
		["a", -1240.0, -286.0, -8, 2.1], ["a", -1225.0, -271.0, -6.5, 1.5], ["a", -1209.0, -262.0, -6, 1.35], ["a", -1194.0, -254.0, -4.3, 1.35], ["a", -1184.0, -240.0, -4.3, 1.35], ["a", -1187.0, -222.0, -4.3, 1.35],
		["a", -1173.0, -212.0, -4.3, 1.35], ["a", -1157.0, -219.0, -4.3, 1.35], ["a", -1141.0, -212.0, -4.3, 1.35], ["a", -1138.0, -195.0, -4.3, 1.35], ["a", -1150.0, -183.0, -4.3, 1.35], ["a", -1172.2, -169.8, -4.4, 1.35]],
	[["xz", -1157.0, -147.0, 1.5], ["xz", -1168.0, -158.0, 1.5], ["xz", -1176.0, -166.0, 1.6], ["xz", -1184.0, -174.0, 1.5], ["xz", -1195.0, -185.0, 1.5]],
	[["xz", -1000.8, -740.5, 2.2], ["a", -1017.0, -730.0, -4.3, 1.35], ["a", -1033.0, -731.0, -4.3, 1.35], ["a", -1046.0, -742.0, -4.3, 1.35], ["a", -1057.0, -745.0, -9, 1.35], ["a", -1066.0, -742.0, -10, 1.35],
		["a", -1078.0, -736.0, -6, 1.35], ["a", -1091.0, -740.0, -4.3, 1.35], ["a", -1107.0, -736.0, -4.3, 1.35], ["a", -1114.0, -722.0, -4.3, 1.35], ["a", -1104.0, -710.0, -4.3, 1.35], ["a", -1106.0, -694.0, -4.3, 1.35],
		["a", -1120.0, -686.0, -4.3, 1.35], ["a", -1120.0, -670.0, -4.3, 1.35], ["a", -1106.0, -660.0, -4.3, 1.35], ["a", -1108.0, -644.0, -4.3, 1.35], ["a", -1122.0, -634.0, -4.3, 1.35], ["a", -1120.0, -618.0, -4.3, 1.35],
		["a", -1107.0, -608.0, -4.3, 1.35], ["a", -1100.0, -594.0, -4.3, 1.35], ["a", -1108.0, -580.0, -4.3, 1.35], ["a", -1124.0, -576.0, -4.3, 1.35], ["a", -1138.0, -584.0, -4.3, 1.35], ["a", -1150.0, -594.0, -4.3, 1.35],
		["a", -1166.0, -588.0, -4.3, 1.35], ["a", -1170.0, -572.0, -4.3, 1.35], ["a", -1182.0, -564.0, -4.3, 1.35], ["a", -1198.0, -570.0, -4.3, 1.35], ["a", -1210.0, -560.0, -4.3, 1.35], ["a", -1206.0, -544.0, -7.5, 1.35],
		["a", -1216.0, -522.0, -4.3, 1.35], ["a", -1206.0, -508.0, -5.5, 1.35], ["a", -1197.0, -510.5, -15.0, 1.2]],
	[["xz", -895.5, -733.5, 2.2], ["xz", -903.0, -734.5, 1.35], ["xz", -911.0, -736.5, 1.35], ["xz", -918.0, -741.0, 1.35], ["xz", -925.0, -750.0, 1.35], ["xz", -928.0, -756.5, 1.35],
		["xz", -933.0, -761.0, 1.35], ["a", -944.0, -755.0, -4.3, 1.35], ["a", -956.0, -766.0, -4.3, 1.35], ["a", -971.0, -761.0, -4.3, 1.35], ["a", -978.0, -746.0, -4.3, 1.35], ["xz", -990.0, -742.6, 1.35],
		["xz", -999.2, -740.5, 1.35]],
	[["xz", -876.0, -792.0, 3.4], ["xz", -893.0, -809.0, 3.4], ["xz", -911.0, -829.0, 3.8], ["xz", -930.0, -846.0, 3.4], ["xz", -950.0, -866.0, 3.4]],
	[["a", -764.0, -814.0, -14, 1.2], ["a", -769.0, -811.0, -4.3, 1.35], ["a", -783.0, -806.0, -4.3, 1.35], ["a", -797.0, -814.0, -4.3, 1.35], ["a", -801.0, -830.0, -4.3, 1.35], ["a", -815.0, -838.0, -4.3, 1.35],
		["a", -830.0, -832.0, -4.3, 1.35], ["a", -844.0, -824.0, -4.3, 1.35], ["a", -858.0, -832.0, -4.3, 1.35], ["a", -862.0, -847.0, -4.3, 1.35], ["a", -875.0, -855.0, -4.3, 1.35], ["a", -889.0, -850.0, -4.3, 1.35],
		["a", -899.4, -840.6, -5.5, 1.35]]]
# streams that fall over an edge: [stream, on to this stream]
const FAELLE := [[1, 2], [4, 3], [6, 5]]
const BACH_W := 1.35                   # half width of the water
const WAND_K := 0.68                    # height of the walls (as in Kapitel 7: sky over them)
const SONNE := Vector2(0.96, 0.28)     # towards the morning sun: the walls on that side are lower

static var pts := PackedVector2Array()  # the axis, every metre
static var ss := PackedFloat32Array()   # s at each point
static var ws := PackedFloat32Array()   # half width
static var ys := PackedFloat32Array()   # floor
static var hs := PackedFloat32Array()   # wall height
static var kreise: Array = []           # [p, r, floor y, wall height, s, lane, near step or -1] - all discs
static var _grid := {}                  # Vector2i (16 m) -> indices of discs near it
static var _kach := {}                  # Vector2i (32 m) -> [D, floor, wall height, s, half width] PackedFloat32Array (K + 1)²
static var bach := PackedVector2Array()
static var bach_y := PackedFloat32Array()
static var bach_w := PackedFloat32Array()     # half width of the water at each point
static var bach_i: Array = []           # per stream: [first, one after the last] index
static var sperren := {}                # name out of SPERREN -> closed (true)
static var stufen_t: Array = []         # where on its lane each step is (m)
static var _ngrid := {}                 # Vector2i (16 m) -> indices of NASEN near it
static var _pgrid := {}                 # Vector2i (16 m) -> indices of the axis / trail in it
static var _pfgrid := {}
static var _pngrid := {}
static var pfad := PackedVector2Array()        # the trail, one point per point of the axis
static var pfad_n := PackedVector2Array()      # the trails of the second lanes and side places
static var _bgrid := {}                 # Vector2i (8 m) -> indices of the stream within 8 … 16 m
static var _hl: Array = []              # HOEHLEN: [points, lengths, r, closed, box]
static var _n1: FastNoiseLite
static var _n2: FastNoiseLite
static var gen_ms := 0


static func _cr(a: float, b: float, c: float, d: float, t: float) -> float:
	return 0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (3.0 * b - a - 3.0 * c + d) * t * t * t)


static func _linie(L: Array, step: float) -> Array:
	"""a smooth curve (Catmull-Rom) through the points of L, the other values blended: [[x, z, …], …] every step m"""
	var roh := []
	for i in range(L.size() - 1):
		var p0: Array = L[maxi(i - 1, 0)]
		var p1: Array = L[i]
		var p2: Array = L[i + 1]
		var p3: Array = L[mini(i + 2, L.size() - 1)]
		var n := maxi(4, int(Vector2(p1[0], p1[1]).distance_to(Vector2(p2[0], p2[1])) * 4.0))
		for k in range(n):
			var t := float(k) / n
			var e := [_cr(p0[0], p1[0], p2[0], p3[0], t), _cr(p0[1], p1[1], p2[1], p3[1], t)]
			for v in range(2, p1.size()):
				e.append(lerpf(float(p1[v]), float(p2[v]), t if v == 3 else smoothstep(0.0, 1.0, t)))
			roh.append(e)
	roh.append(L[-1].duplicate())
	var out := [roh[0]]
	for e in roh:
		if Vector2(e[0], e[1]).distance_to(Vector2(out[-1][0], out[-1][1])) >= step:
			out.append(e)
	return out


static func generate() -> void:
	if not pts.is_empty():
		return
	var t0 := Time.get_ticks_msec()
	_n1 = FastNoiseLite.new()
	_n1.seed = 707
	_n1.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_n1.frequency = 1.0 / 22.0
	_n1.fractal_octaves = 3
	_n2 = FastNoiseLite.new()
	_n2.seed = 71
	_n2.frequency = 1.0 / 6.0
	_n2.fractal_octaves = 2
	for H in HOEHLEN:
		var hp := PackedVector2Array()
		var hl := PackedFloat32Array()
		var box := Rect2(H["p"][0][0], H["p"][0][1], 0, 0)
		for e in H["p"]:
			hp.append(Vector2(e[0], e[1]))
			hl.append(0.0 if hl.is_empty() else hl[-1] + hp[-1].distance_to(hp[-2]))
			box = box.expand(hp[-1])
		_hl.append([hp, hl, float(H["r"]), bool(H["zu"]), box.grow(float(H["r"]) + 1.0)])
	var acc := 0.0
	for e in _linie(ACHSE, 1.0):
		var p := Vector2(e[0], e[1])
		if not pts.is_empty():
			acc += p.distance_to(pts[-1])
		_merk(_pgrid, p, pts.size())
		pts.append(p)
		ss.append(acc)
		ws.append(e[2])
		ys.append(e[3])
		hs.append(e[4])
	var glatt := ys.duplicate()                               # no terraces between the points of the list
	for k in range(ys.size()):
		var su := 0.0
		for j in range(-5, 6):
			su += ys[clampi(k + j, 0, ys.size() - 1)]
		glatt[k] = su / 11.0
	ys = glatt
	var spuren := {}
	for S in SPUREN:
		var L := []
		var t := 0.0
		for e in _linie(S["p"], 2.0):
			if not L.is_empty():
				t += Vector2(e[0], e[1]).distance_to(Vector2(L[-1][0], L[-1][1]))
			L.append(e + [t])
		spuren[int(S["id"])] = [L, bool(S["zu"])]
	for st in STUFEN:
		stufen_t.append(ss[naechst(Vector2(st[2], st[3]))])
	for k in range(0, pts.size(), 2):
		kreise.append(_kreis(pts[k], ws[k], ys[k], hs[k], ss[k], 0, ss[k]))
	for L in NISCHEN:
		var i0 := naechst(Vector2(L[0][0], L[0][1]))
		for e in _linie(L, 2.0):
			kreise.append(_kreis(Vector2(e[0], e[1]), e[2], ys[i0] + float(e[3]), hs[i0] * 0.75, ss[i0], 0, ss[i0]))
			_merk(_pngrid, Vector2(e[0], e[1]), pfad_n.size())
			pfad_n.append(Vector2(e[0], e[1]))
	for S in SCHLUCHTEN:
		var c := Vector2(S[0], S[1])
		var i0 := naechst(c)
		var q := Vector2(-float(S[3]), S[2])
		var a := -float(S[6])
		while a <= float(S[6]):
			var r: float = float(S[7]) * (1.0 - 0.45 * smoothstep(0.55, 1.0, absf(a) / float(S[6])))
			kreise.append(_kreis(c + q * a, r, ys[i0], hs[i0], ss[i0], 0, ss[i0]))
			a += 2.0
	for k in range(pts.size()):                              # the floor of the axis with the steps
		for q in range(STUFEN.size()):
			if ss[k] > float(stufen_t[q]):
				ys[k] += float(STUFEN[q][6])
	for id in spuren:
		var L: Array = spuren[id][0]
		var a0 := naechst(Vector2(L[0][0], L[0][1]))
		var a1 := naechst(Vector2(L[-1][0], L[-1][1])) if spuren[id][1] else a0
		for e in L:
			var u: float = e[5] / float(L[-1][5])
			kreise.append(_kreis(Vector2(e[0], e[1]), e[2], lerpf(ys[a0], ys[a1], u) + float(e[3]), e[4], lerpf(ss[a0], ss[a1], u), id, e[5]))
			_merk(_pngrid, Vector2(e[0], e[1]), pfad_n.size())
			pfad_n.append(Vector2(e[0], e[1]))
	for i in range(NASEN.size()):
		var n: Array = NASEN[i]
		for a in range(int(floor((n[0] - 14.0) / 16.0)), int(floor((n[0] + 14.0) / 16.0)) + 1):
			for b in range(int(floor((n[1] - 14.0) / 16.0)), int(floor((n[1] + 14.0) / 16.0)) + 1):
				if not _ngrid.has(Vector2i(a, b)):
					_ngrid[Vector2i(a, b)] = PackedInt32Array()
				_ngrid[Vector2i(a, b)].append(i)
	for i in range(kreise.size()):
		var p: Vector2 = kreise[i][0]
		for a in range(int(floor((p.x - 48.0) / 16.0)), int(floor((p.x + 48.0) / 16.0)) + 1):
			for b in range(int(floor((p.y - 48.0) / 16.0)), int(floor((p.y + 48.0) / 16.0)) + 1):
				var key := Vector2i(a, b)
				if not _grid.has(key):
					_grid[key] = PackedInt32Array()
				_grid[key].append(i)
	var qs := PackedFloat32Array()                           # the trail: right of the middle, in the middle at the narrow places
	for k in range(pts.size()):
		var w := 2.1 * smoothstep(4.0, 7.5, ws[k])
		for z in PFAD_MITTE:
			w *= smoothstep(float(z[2]) * 0.6, float(z[2]), pts[k].distance_to(Vector2(z[0], z[1])))
		qs.append(w)
	for k in range(pts.size()):
		var su := 0.0
		for j in range(-6, 7):
			su += qs[clampi(k + j, 0, qs.size() - 1)]
		pfad.append(pts[k] + quer(k) * (su / 13.0))
		_merk(_pfgrid, pfad[-1], k)
	for B in BAECHE:
		var roh := []
		for e in B:
			if e[0] == "xz":
				roh.append([e[1], e[2], e[3]])
			else:
				var ka := naechst(Vector2(e[1], e[2]))
				var p := pts[ka] + quer(ka) * float(e[3])
				roh.append([p.x, p.y, e[4]])
		var i0 := bach.size()
		var L := _linie(roh, 1.0)
		for i in range(L.size()):
			var p := Vector2(L[i][0], L[i][1])
			if i > 4 and i < L.size() - 6:                        # small windings of its own
				var d := (p - bach[-1]).normalized()
				p += Vector2(-d.y, d.x) * 0.45 * sin(i * 0.37) * (1.0 - smoothstep(1.6, 2.4, float(L[i][2])))
			bach.append(p)
			bach_w.append(L[i][2])
			var y: float = float(_form(p)[1]) - tiefe(p) - 0.42
			bach_y.append(y if i == 0 else minf(y, bach_y[-1] - 0.003))        # water never runs uphill
		bach_i.append([i0, bach.size()])
	for k in range(bach.size()):
		var c := Vector2i(int(floor(bach[k].x / 8.0)), int(floor(bach[k].y / 8.0)))
		for a in range(-1, 2):
			for b in range(-1, 2):
				if not _bgrid.has(c + Vector2i(a, b)):
					_bgrid[c + Vector2i(a, b)] = PackedInt32Array()
				_bgrid[c + Vector2i(a, b)].append(k)
	gen_ms = Time.get_ticks_msec() - t0


static func tiefe(p: Vector2) -> float:
	"""how far the ground goes down here in a gorge (0 = none)"""
	for S in SCHLUCHTEN:
		var v := p - Vector2(S[0], S[1])
		var a := absf(v.x * float(S[2]) + v.y * float(S[3]))
		if a < float(S[4]) and absf(v.y * float(S[2]) - v.x * float(S[3])) < float(S[6]) + 16.0:
			return float(S[5]) * (1.0 - smoothstep(float(S[4]) - 0.7, float(S[4]), a))
	return 0.0


static func hoehle(p: Vector2) -> Vector2:
	"""(m behind the nearest open mouth - < 0 in front of it, -99 far away; index of the cave or -1)"""
	for i in range(_hl.size()):
		var H: Array = _hl[i]
		if not (H[4] as Rect2).has_point(p):
			continue
		var P: PackedVector2Array = H[0]
		var bd := INF
		var t := 0.0
		for k in range(P.size() - 1):
			var c := Geometry2D.get_closest_point_to_segment(p, P[k], P[k + 1])
			var d := c.distance_to(p)
			if d < bd:
				bd = d
				t = float(H[1][k]) + c.distance_to(P[k])
		if bd > float(H[2]):
			continue
		var l: float = H[1][-1]
		if t < 0.01:                                             # in front of the first mouth
			return Vector2(minf(0.0, (p - P[0]).dot((P[1] - P[0]).normalized())), i)
		if not H[3]:
			if t > l - 0.01:
				return Vector2(minf(0.0, (P[-1] - p).dot((P[-1] - P[-2]).normalized())), i)
			t = minf(t, l - t)
		return Vector2(t, i)
	return Vector2(-99.0, -1.0)


static func dunkel(p: Vector2) -> float:
	"""0 = daylight … 1 = deep in a cave (the last one has light from above)"""
	var h := hoehle(p)
	if h.y < 0.0 or h.x <= 0.0:
		return 0.0
	return smoothstep(0.5, 9.0, h.x) * (0.42 if int(h.y) == HOEHLEN.size() - 1 else 1.0)


static func decke(x: float, z: float) -> float:
	"""the roof of a cave over a point (absolute); INF = open sky"""
	var p := Vector2(x, z)
	var h := hoehle(p)
	if h.y < 0.0 or h.x < 0.0:
		return INF
	var D := maxf(abstand(x, z), 0.0)
	return boden(x, z) + 3.0 + 0.62 * D + 0.5 * _n2.get_noise_2d(x * 1.3 + 31.0, z * 1.3)


static func _merk(g: Dictionary, p: Vector2, i: int) -> void:
	var c := Vector2i(int(floor(p.x / 16.0)), int(floor(p.y / 16.0)))
	if not g.has(c):
		g[c] = PackedInt32Array()
	g[c].append(i)


static func _kreis(p: Vector2, r: float, y: float, h: float, s: float, spur: int, t: float) -> Array:
	"""a disc of the free ground; the steps it is well past are in its floor, one that is near stays apart (its line counts)"""
	var nah := -1
	for q in range(STUFEN.size()):
		if int(STUFEN[q][1]) != spur:
			continue
		if absf(t - float(stufen_t[q])) < 10.0:
			nah = q
		elif t > float(stufen_t[q]):
			y += float(STUFEN[q][6])
	return [p, r, y, h, s, spur, nah]


static func _stufe(q: int, p: Vector2) -> float:
	"""0 … height of the step q at a point (its line, a little uneven)"""
	var st: Array = STUFEN[q]
	var d := (p.x - float(st[2])) * float(st[4]) + (p.y - float(st[3])) * float(st[5])
	return float(st[6]) * smoothstep(-0.3, 0.3, d)


static func quer(k: int) -> Vector2:
	"""to the right (going on) at point k of the axis"""
	var d := (pts[mini(k + 2, pts.size() - 1)] - pts[maxi(k - 2, 0)]).normalized()
	return Vector2(-d.y, d.x)


static func naechst(p: Vector2) -> int:
	var b := 0
	var bd := INF
	var cx := int(floor(p.x / 16.0))
	var cz := int(floor(p.y / 16.0))
	for r in [1, 3]:                                         # (the cells round the point; far away: all)
		for a in range(cx - r, cx + r + 1):
			for c in range(cz - r, cz + r + 1):
				for i in _pgrid.get(Vector2i(a, c), []):
					var d := p.distance_squared_to(pts[i])
					if d < bd:
						bd = d
						b = i
		if bd <= 256.0 * r * r:
			return b
	for i in range(pts.size()):
		var d := p.distance_squared_to(pts[i])
		if d < bd:
			bd = d
			b = i
	return b


static func s_bei(p: Vector2) -> float:
	return ss[naechst(p)] if not pts.is_empty() else 0.0


static func laenge() -> float:
	return ss[-1]


static func punkt(s: float, q := 0.0) -> Vector2:
	"""the point at s m along the axis, q m to the right"""
	var k := clampi(int(round(s / maxf(laenge(), 1.0) * (pts.size() - 1))), 0, pts.size() - 1)
	while k > 0 and ss[k] > s:
		k -= 1
	while k < pts.size() - 1 and ss[k + 1] <= s:
		k += 1
	return pts[k] + quer(k) * q


static func _form(p: Vector2) -> Array:
	"""[D, floor y, wall height, s] at a point, from the discs near it ([-60, …] far away)"""
	var idx = _grid.get(Vector2i(int(floor(p.x / 16.0)), int(floor(p.y / 16.0))), null)
	if idx == null:
		return [-60.0, 690.0, 12.0, 0.0, p, 9.0]
	var best := -INF
	var bi := 0
	var vs := PackedFloat32Array()
	vs.resize(idx.size())
	var o := 0
	for i in idx:
		var kr: Array = kreise[i]
		var v: float = kr[1] - p.distance_to(kr[0])
		vs[o] = v
		o += 1
		if v > best:
			best = v
			bi = i
	var wsum := 0.0
	var y := 0.0
	var h := 0.0
	for k in range(vs.size()):
		if best - vs[k] < 7.0:
			var kr: Array = kreise[idx[k]]
			var w := exp((vs[k] - best) / 1.6)
			wsum += w
			y += (kr[2] + (_stufe(kr[6], p) if kr[6] >= 0 else 0.0)) * w
			h += kr[3] * w
	y /= wsum
	h /= wsum
	var breit := float(kreise[bi][1])
	var D := best
	var am := clampf((breit - 1.5) / 6.0, 0.0, 1.0)            # the narrow passage keeps its width
	D += am * (_n1.get_noise_2dv(p) * 3.2 + _n2.get_noise_2dv(p) * 0.8)
	for ni in _ngrid.get(Vector2i(int(floor(p.x / 16.0)), int(floor(p.y / 16.0))), []):
		var n: Array = NASEN[ni]
		if absf(p.x - n[0]) > 14.0 or absf(p.y - n[1]) > 14.0:
			continue
		var a := p.distance_to(Vector2(n[0], n[1])) - float(n[2]) + _n2.get_noise_2dv(p) * 1.1
		var k := clampf(0.5 + 0.5 * (a - D) / 1.6, 0.0, 1.0)      # smooth minimum: noses grow out of the wall
		D = lerpf(a, D, k) - 1.6 * k * (1.0 - k)
	return [D, y, h, float(kreise[bi][4]), kreise[bi][0], breit]


static func _boden(p: Vector2, D: float, y: float, breit: float) -> float:
	"""the walkable floor: gentle bumps, a bank of soil and scree at the foot of the walls, the bed of the stream"""
	var am := lerpf(0.2, 1.0, smoothstep(1.8, 5.5, breit))
	var h := y + am * (_n1.get_noise_2d(p.x * 1.3 + 50.0, p.y * 1.3) * 0.75 + _n2.get_noise_2d(p.x * 0.8, p.y * 0.8 + 9.0) * 0.14)
	var u := 1.0 - clampf(D / 4.5, 0.0, 1.0)
	h += am * 1.25 * u * u
	h -= tiefe(p)
	var b := bach_bei(p)
	if b.x < 5.0:
		var bett := b.y - 0.38 + 0.12 * _n2.get_noise_2dv(p * 2.0)
		var k := smoothstep(BACH_W * 0.75, BACH_W + 1.9, b.x)
		for pl in PLATTEN:                                     # a slab lies over it
			if absf(p.x - pl[0]) < 4.0 and absf(p.y - pl[1]) < 4.0:
				k = maxf(k, 1.0 - smoothstep(float(pl[2]) - 0.2, float(pl[2]) + 0.7, p.distance_to(Vector2(pl[0], pl[1]))))
				h = lerpf(h, b.y + 0.5, k)
		h = lerpf(minf(h, bett), h, k)
	for bk in BECKEN:
		if absf(p.x - bk[0]) < 4.0 and absf(p.y - bk[1]) < 4.0:
			h -= float(bk[3]) * (1.0 - smoothstep(float(bk[2]) * 0.55, float(bk[2]) + 0.5, p.distance_to(Vector2(bk[0], bk[1]))))
	for a in ABSAETZE:
		if p.x >= a[0] and p.x <= a[2] and p.y >= a[1] and p.y <= a[3]:
			h = maxf(h, a[4])
	return h


static func bach_bei(p: Vector2) -> Vector2:
	"""(distance to the middle of the stream, level of the water there)"""
	var bd := INF
	var bi := 0
	for i in _bgrid.get(Vector2i(int(floor(p.x / 8.0)), int(floor(p.y / 8.0))), []):
		var d := p.distance_squared_to(bach[i])
		if d < bd:
			bd = d
			bi = i
	# (a wide place: as if one were nearer to the middle - all users compare with BACH_W)
	return Vector2(maxf(0.0, sqrt(bd) - (bach_w[bi] - BACH_W)) if bd < INF else INF, bach_y[bi] if bach_y.size() > 0 else 0.0)


static func pfad_d(p: Vector2) -> float:
	"""distance to the trail (30 = far)"""
	var bd := 900.0
	var cx := int(floor(p.x / 16.0))
	var cz := int(floor(p.y / 16.0))
	for a in range(cx - 1, cx + 2):
		for c in range(cz - 1, cz + 2):
			for i in _pfgrid.get(Vector2i(a, c), []):
				bd = minf(bd, p.distance_squared_to(pfad[i]))
			for i in _pngrid.get(Vector2i(a, c), []):
				bd = minf(bd, p.distance_squared_to(pfad_n[i]) * 1.6 + 0.02)
	return sqrt(bd)


static func _werte(p: Vector2) -> Array:
	"""[D, floor, wall height, s] at a point"""
	var f := _form(p)
	var D: float = f[0]
	var b: float = _boden(p, maxf(D, 0.0), f[1], f[5]) if D > -6.0 else float(f[1]) + 1.2 - tiefe(p)
	var h: float = f[2]
	var weg := (p - (f[4] as Vector2)).normalized()
	h += _n1.get_noise_2d(p.x * 0.55, p.y * 0.55 + 300.0) * 7.0
	h -= 9.0 * maxf(0.0, weg.dot(SONNE.normalized())) * smoothstep(-22.0, -10.0, D)
	if float(f[3]) < 10.0:                                    # the resting place: open to the west, as one knows it
		h -= 11.0 * maxf(0.0, weg.dot(Vector2(-1.0, -0.12)))
	h *= WAND_K
	h = maxf(8.0, h)
	for w in FENSTER:
		var d := p.distance_to(Vector2(w[0], w[1]))
		if d < float(w[2]) and D < 3.0:
			h = lerpf(maxf(0.6, float(w[3]) - b), h, smoothstep(float(w[2]) * 0.55, float(w[2]), d))
	return [D, b, h, f[3], f[5]]


static func kachel(key: Vector2i) -> Array:
	"""the 32-m tile: [D, floor, wall height, s, half width] in a (K + 1)² raster - computed when somebody first asks, then kept"""
	if not _kach.has(key):
		_kach[key] = _rechne(key)
	return _kach[key]


static func alle_kacheln() -> void:
	"""all tiles of the valley (else each when somebody first asks)"""
	var keys := []
	var R := bereich()
	for kz in range(R.position.y, R.end.y):
		for kx in range(R.position.x, R.end.x):
			if nah((kx + 0.5) * K, (kz + 0.5) * K) and not _kach.has(Vector2i(kx, kz)):
				keys.append(Vector2i(kx, kz))
	# (tried on several threads at once, 23.12.2026: GDScript lost values of static functions there - so one after the other)
	for k in keys:
		_kach[k] = _rechne(k)


static func _rechne(key: Vector2i) -> Array:
	var n := K + 1
	var A := PackedFloat32Array()
	var B := PackedFloat32Array()
	var C := PackedFloat32Array()
	var S := PackedFloat32Array()
	A.resize(n * n)
	B.resize(n * n)
	C.resize(n * n)
	S.resize(n * n)
	var W := PackedFloat32Array()
	W.resize(n * n)
	# first a 4-m raster; deep in the rock (nobody goes there) that is enough
	var m := K / 4 + 1
	var gr := []
	for j in range(m):
		for i in range(m):
			gr.append(_werte(Vector2(key.x * K + i * 4, key.y * K + j * 4)))
	for j in range(n):
		for i in range(n):
			var gi := mini(i / 4, m - 2)
			var gj := mini(j / 4, m - 2)
			var a: Array = gr[gj * m + gi]
			var b: Array = gr[gj * m + gi + 1]
			var c: Array = gr[gj * m + m + gi]
			var d: Array = gr[gj * m + m + gi + 1]
			var o := j * n + i
			var e: Array
			if maxf(maxf(a[0], b[0]), maxf(c[0], d[0])) < -9.0:
				var u := (i - gi * 4) * 0.25
				var v := (j - gj * 4) * 0.25
				e = []
				for q in range(5):
					e.append(lerpf(lerpf(a[q], b[q], u), lerpf(c[q], d[q], u), v))
			else:
				e = _werte(Vector2(key.x * K + i, key.y * K + j))
			A[o] = e[0]
			B[o] = e[1]
			C[o] = e[2]
			S[o] = e[3]
			W[o] = e[4]
	return [A, B, C, S, W]


static func wert(x: float, z: float, was: int) -> float:
	"""bilinear from the tiles: was 0 = D, 1 = floor, 2 = wall height (over the rim, not over the ground of a gorge), 3 = s, 4 = half width there"""
	var i := int(floor(x))
	var j := int(floor(z))
	var kx := floori(x / K)
	var kz := floori(z / K)
	var T: PackedFloat32Array = kachel(Vector2i(kx, kz))[was]
	var o := (j - kz * K) * (K + 1) + (i - kx * K)
	var u := x - i
	var v := z - j
	return lerpf(lerpf(T[o], T[o + 1], u), lerpf(T[o + K + 1], T[o + K + 2], u), v)


static func nah(x: float, z: float) -> bool:
	"""is there anything of this valley round the point?"""
	return _grid.has(Vector2i(int(floor(x / 16.0)), int(floor(z / 16.0))))


static func abstand(x: float, z: float) -> float:
	return wert(x, z, 0) if nah(x, z) else -60.0


static func boden(x: float, z: float) -> float:
	return wert(x, z, 1)


static func hoehe(x: float, z: float) -> float:
	"""what one stands on (figure, Maggie, camera): the floor, in the rock steeply up to the top of the wall"""
	if not nah(x, z):
		return 712.0
	var D := wert(x, z, 0)
	var h := wert(x, z, 1)
	if D < 0.25:
		h += minf((0.25 - D) * 7.0, maxf(wert(x, z, 2), 1.7) + tiefe(Vector2(x, z)) + 0.35 * maxf(-D - 4.0, 0.0))   # (a low window stops one too)
	for n in sperren:
		if sperren[n] and Vector2(x, z).distance_to(Vector2(SPERREN[n][0], SPERREN[n][1])) < float(SPERREN[n][2]):
			h += 5.0
	return h


static func gesperrt(p: Vector2) -> bool:
	"""is the point in a hidden passage that is still closed? (Maggie, Lia)"""
	for n in sperren:
		if sperren[n] and p.distance_to(Vector2(SPERREN[n][0], SPERREN[n][1])) < float(SPERREN[n][2]):
			return true
	return false


static func grad_d(p: Vector2, r := 1.5) -> Vector2:
	var g := Vector2(abstand(p.x + r, p.y) - abstand(p.x - r, p.y), abstand(p.x, p.y + r) - abstand(p.x, p.y - r))
	return g.normalized() if g.length() > 0.0001 else Vector2(0, 1)


static func bereich() -> Rect2i:
	"""the tiles that hold the valley (32-m tiles)"""
	var r := Rect2(pts[0], Vector2.ZERO)
	for kr in kreise:
		r = r.expand(kr[0])
	r = r.grow(56.0)
	return Rect2i(int(floor(r.position.x / K)), int(floor(r.position.y / K)), int(ceil(r.size.x / K)) + 1, int(ceil(r.size.y / K)) + 1)


static func waende(ds: float) -> Array:
	"""the foot of the walls: closed lines D = 0 out of the 1-m raster (marching squares), smoothed, a point every ds m; the
	valley lies on the left of the line. Returns PackedVector2Array …"""
	var nxt := {}
	var pos := {}
	var R := bereich()
	for kz in range(R.position.y, R.end.y):
		for kx in range(R.position.x, R.end.x):
			var key := Vector2i(kx, kz)
			if not nah((kx + 0.5) * K, (kz + 0.5) * K):
				continue
			var A: PackedFloat32Array = kachel(key)[0]
			for j in range(K):
				for i in range(K):
					var o := j * (K + 1) + i
					var v := [A[o], A[o + 1], A[o + K + 2], A[o + K + 1]]
					var c := (1 if v[0] > 0.0 else 0) | (2 if v[1] > 0.0 else 0) | (4 if v[2] > 0.0 else 0) | (8 if v[3] > 0.0 else 0)
					if c == 0 or c == 15:
						continue
					var x := kx * K + i
					var z := kz * K + j
					# edges of the cell: 0 top (x, z)-(x+1, z), 1 right, 2 bottom, 3 left; ids shared with the neighbours
					var eid := [Vector3i(x, z, 0), Vector3i(x + 1, z, 1), Vector3i(x, z + 1, 0), Vector3i(x, z, 1)]
					var ep := [Vector2(x + v[0] / (v[0] - v[1]) if v[0] != v[1] else x + 0.5, z), Vector2(x + 1, z + v[1] / (v[1] - v[2]) if v[1] != v[2] else z + 0.5),
							Vector2(x + v[3] / (v[3] - v[2]) if v[3] != v[2] else x + 0.5, z + 1), Vector2(x, z + v[0] / (v[0] - v[3]) if v[0] != v[3] else z + 0.5)]
					var seg: Array = {1: [[3, 0]], 2: [[0, 1]], 4: [[1, 2]], 8: [[2, 3]], 3: [[3, 1]], 6: [[0, 2]], 12: [[1, 3]], 9: [[2, 0]],
							14: [[0, 3]], 13: [[1, 0]], 11: [[2, 1]], 7: [[3, 2]], 5: [[3, 0], [1, 2]], 10: [[0, 1], [2, 3]]}[c]
					for sg in seg:
						nxt[eid[sg[0]]] = eid[sg[1]]
						pos[eid[sg[0]]] = ep[sg[0]]
						pos[eid[sg[1]]] = ep[sg[1]]
	var out := []
	while not nxt.is_empty():
		var a = nxt.keys()[0]
		var L := PackedVector2Array()
		var e = a
		while nxt.has(e):
			L.append(pos[e])
			var f = nxt[e]
			nxt.erase(e)
			e = f
		if L.size() < 8:
			continue
		for _r in range(2):
			var M := L.duplicate()
			for i in range(L.size()):
				M[i] = L[i] * 0.5 + (L[(i + 1) % L.size()] + L[(i - 1 + L.size()) % L.size()]) * 0.25
			L = M
		var g := 0.0
		for i in range(L.size()):
			g += L[i].distance_to(L[(i + 1) % L.size()])
		var n := maxi(8, int(round(g / ds)))
		var st := g / n
		var Q := PackedVector2Array()
		var rest := 0.0
		for i in range(L.size()):
			var p := L[i]
			var q := L[(i + 1) % L.size()]
			var l := p.distance_to(q)
			while rest < l and Q.size() < n:
				Q.append(p.lerp(q, rest / maxf(l, 0.0001)))
				rest += st
			rest -= l
		out.append(Q)
	return out


static func strahl(p: Vector2, d: Vector2, maxl := 200.0) -> float:
	"""how far one sees from p in the direction d until a wall (m)"""
	var t := 0.0
	while t < maxl:
		var D := abstand(p.x + d.x * t, p.y + d.y * t)
		if D <= 0.0:
			return t
		t += clampf(D * 0.7, 0.4, 6.0)
	return maxl


static func info() -> Dictionary:
	return {"gen_ms": gen_ms, "laenge": snappedf(laenge(), 0.1), "kacheln": _kach.size()}
