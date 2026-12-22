extends RefCounted
## Kapitel 7 (Probestück, 22.12.2026): das Gelände des verwinkelten Tals – nur Rechnung, kein Bild (das baut kit_k7_welt.gd).
## Eigene kleine Welt statt des Rasters von Kapitel 6: ein SCHLAUCH entlang eines Weges, gespeichert in Kacheln von 32 m nur
## dort, wo das Tal ist. Darum kostet Länge fast nichts (3 km × ~90 m statt 1,4 × 2 km Fläche) und der Weg darf irgendwohin
## gehen (Tal-Koordinaten wie bergtal.gd: x = Osten, z = Süden, y = m ü. M. − 1500); keine Grenzen X0 / X1 / Z0 / Z1.
## Kern ist D(x, z) = Abstand zur Felswand in m (> 0 im Tal, < 0 im Fels):
##   Kreise entlang ACHSE (halbe Breite je Punkt) ∪ LICHTUNGEN ∪ NISCHEN − NASEN (Felsnasen, Felsblöcke), dazu Rauschen.
## Die Wand steht genau auf der Linie D = 0 (waende(): Linien aus dem 1-m-Raster) – dadurch sind Nischen, Gabelungen und
## freistehende Felsen kein Sonderfall. hoehe(x, z) = Talboden, im Fels steil hinauf (Figur, Maggie und Kamera kommen nicht durch).

const Bt = preload("res://scripts/bergtal.gd")

const K := 32                          # tile (m), 1-m cells
# the axis of the valley: [x, z, half width, height of the floor, height of the walls]. Sketch 3 (k7_weg.json) ± 30 m, with
# more bends than the sketch line (every 40–60 m, Entscheide «Breite»)
const ACHSE := [
	[-1404.0, 884.0, 1.35, 683.6, 10.0], [-1406.5, 893.0, 1.3, 683.5, 10.0], [-1403.0, 902.0, 1.35, 683.4, 11.0],
	[-1406.5, 910.0, 1.7, 683.2, 13.0], [-1412.0, 916.0, 5.0, 682.4, 16.0], [-1422.0, 923.0, 8.5, 680.6, 18.0],
	[-1438.0, 928.0, 10.5, 679.9, 21.0], [-1452.0, 919.0, 9.0, 679.4, 20.0], [-1457.0, 902.0, 8.0, 679.0, 18.0],
	[-1470.0, 888.0, 9.5, 678.5, 21.0], [-1488.0, 887.0, 8.5, 678.0, 22.0], [-1500.0, 900.0, 8.0, 677.6, 19.0],
	[-1504.0, 920.0, 8.0, 677.2, 18.0], [-1519.0, 935.0, 9.5, 676.8, 20.0], [-1543.0, 934.0, 15.5, 676.5, 21.0],
	[-1563.0, 923.0, 10.0, 676.1, 20.0], [-1571.0, 904.0, 8.5, 675.6, 19.0], [-1562.0, 886.0, 8.0, 675.2, 19.0],
	[-1547.0, 874.0, 7.0, 674.8, 18.0],
		# 22.12.2026: the rest of the chapter, up to the resting place (from the step on the floor rises gently: the stream comes
		# from the goal and falls over the steps; the first part flows towards the step too - both end in the sinkhole at its foot)
		[-1541.0, 857.0, 7.5, 674.7, 21.8], [-1549.0, 840.0, 9.0, 674.5, 18.6], [-1560.0, 822.0, 9.0, 674.6, 16.7], [-1557.0, 803.0, 10.0, 674.7, 20.5],
		[-1541.0, 789.0, 10.0, 674.9, 20.6], [-1530.0, 773.0, 8.5, 675.0, 15.2], [-1538.0, 757.0, 8.0, 675.2, 14.8], [-1558.0, 748.0, 9.0, 675.4, 19.1],
		[-1574.0, 757.0, 8.5, 675.5, 18.0], [-1592.0, 748.0, 9.0, 675.7, 14.7], [-1603.0, 730.0, 10.0, 675.9, 18.0], [-1618.0, 716.0, 12.0, 676.0, 22.2],
		[-1624.0, 696.0, 11.0, 676.2, 19.2], [-1612.0, 680.0, 8.5, 676.4, 16.4], [-1617.0, 662.0, 8.0, 676.5, 19.7], [-1606.0, 646.0, 9.0, 676.7, 20.4],
		[-1590.0, 638.0, 9.0, 676.8, 15.2], [-1586.0, 621.0, 8.5, 677.0, 14.3], [-1590.0, 604.0, 8.5, 677.1, 18.9], [-1574.0, 592.0, 10.0, 677.3, 18.8],
		[-1556.0, 598.0, 9.0, 677.4, 15.3], [-1542.0, 588.0, 10.0, 677.6, 18.0], [-1546.0, 571.0, 9.0, 677.7, 22.4], [-1562.0, 561.0, 8.0, 677.9, 19.6],
		[-1570.0, 544.0, 8.0, 678.0, 16.0], [-1565.0, 527.0, 8.0, 678.1, 18.8], [-1576.0, 511.0, 8.5, 678.3, 20.1], [-1590.0, 498.0, 9.0, 678.5, 15.3],
		[-1588.0, 480.0, 8.0, 678.6, 14.0], [-1582.0, 464.0, 7.5, 678.7, 18.9], [-1578.0, 448.0, 9.5, 678.9, 19.6], [-1588.0, 430.0, 9.0, 679.0, 16.0],
		[-1580.0, 414.0, 9.0, 679.2, 17.9], [-1563.0, 408.0, 8.5, 679.3, 22.3], [-1549.0, 398.0, 8.5, 679.5, 19.8], [-1531.0, 402.0, 9.0, 679.6, 15.6],
		[-1515.0, 412.0, 8.5, 679.8, 17.9], [-1498.0, 406.0, 9.0, 679.9, 19.9], [-1484.0, 397.0, 11.0, 680.1, 15.6], [-1480.0, 380.0, 13.0, 680.2, 13.9],
		[-1479.0, 364.0, 8.0, 680.3, 18.9], [-1479.0, 355.0, 1.5, 680.4, 20.4], [-1482.0, 343.0, 1.4, 680.5, 16.7], [-1480.0, 331.0, 7.0, 680.6, 17.7],
		[-1470.0, 318.0, 9.0, 680.7, 22.1], [-1456.0, 308.0, 8.5, 680.9, 19.9], [-1452.0, 291.0, 8.5, 681.0, 15.2], [-1464.0, 278.0, 8.5, 681.2, 17.0],
		[-1478.0, 268.0, 9.0, 681.3, 19.6], [-1477.0, 250.0, 9.0, 681.4, 16.0], [-1464.0, 238.0, 9.0, 681.6, 14.0], [-1447.0, 243.0, 8.5, 681.7, 18.9],
		[-1431.0, 232.0, 9.0, 681.9, 21.1], [-1414.0, 240.0, 9.5, 682.0, 17.3], [-1404.0, 222.0, 6.0, 683.2, 17.5], [-1391.0, 211.0, 7.0, 684.8, 21.7],
		[-1375.0, 214.0, 8.0, 685.5, 19.9], [-1363.0, 212.0, 1.5, 685.3, 14.8], [-1353.0, 208.0, 1.5, 683.9, 16.2], [-1342.0, 203.0, 7.5, 682.8, 19.5],
		[-1345.0, 187.0, 8.5, 682.9, 16.6], [-1333.0, 173.0, 8.0, 683.0, 14.3], [-1318.0, 163.0, 8.5, 683.2, 19.0], [-1316.0, 146.0, 8.5, 683.3, 21.7],
		[-1328.0, 133.0, 8.5, 683.5, 17.9], [-1342.0, 121.0, 9.0, 683.6, 17.1], [-1340.0, 103.0, 8.5, 683.8, 21.1], [-1328.0, 92.0, 8.5, 683.9, 19.9],
		[-1327.0, 76.0, 9.0, 684.0, 14.6], [-1311.0, 69.0, 9.0, 684.2, 15.5], [-1296.0, 78.0, 9.5, 684.3, 19.4], [-1277.0, 79.0, 9.0, 684.5, 17.3],
		[-1262.0, 74.0, 8.5, 684.6, 14.7], [-1253.0, 60.0, 8.5, 684.7, 19.0], [-1240.0, 50.0, 10.0, 684.9, 22.2], [-1226.0, 32.0, 14.0, 685.1, 18.3]]
const SPALT_S := 29.0                  # up to here the dark passage (m along the axis)
const DACH_S := [2.0, 23.5]            # the roof over it
const WIESE_C := Vector2(-1543.0, 934.0)
# side places: chains of [x, z, half width, floor above the valley floor there]
const NISCHEN := [
	[[-1463.0, 891.0, 4.5, 0.0], [-1459.0, 880.0, 2.5, 0.5], [-1452.5, 873.0, 3.2, 0.9], [-1445.0, 871.0, 5.2, 1.0]],
		[[-1527.0, 770.0, 4.0, 0.0], [-1518.5, 765.0, 2.6, 0.3], [-1510.0, 767.0, 2.8, 0.6], [-1503.0, 772.0, 5.0, 0.7]],         # 2 ammonites
		[[-1593.0, 604.0, 4.0, 0.0], [-1602.0, 598.0, 2.6, 0.3], [-1609.0, 590.0, 2.8, 0.5], [-1613.0, 581.0, 5.2, 0.5]],         # 3 the still spring
		[[-1549.0, 402.0, 4.0, 0.0], [-1547.0, 412.0, 2.7, 0.3], [-1541.0, 420.0, 3.0, 0.6], [-1534.0, 427.0, 6.2, 0.8]],         # 4 the hollow arolla pine
		[[-1482.0, 329.0, 4.0, 0.0], [-1491.0, 324.0, 2.6, 0.4], [-1500.0, 322.0, 3.0, 0.9], [-1509.0, 316.0, 6.0, 1.2]],         # 5 the ibex goats
		[[-1300.0, 80.0, 4.0, 0.0], [-1304.0, 90.0, 2.6, 0.3], [-1301.0, 98.0, 3.0, 0.5], [-1294.0, 105.0, 5.4, 0.6]]]            # 6 the old wall
# second lanes beside the axis (forks): {id, von / bis: where they leave / join the axis, p: [x, z, half width, floor over the line between
# the floors of both ends (without the steps), height of the walls]}
const SPUREN := [
	{"id": 1, "p": [[-1541.0, 588.0, 5.0, 0.0, 17.0], [-1528.0, 588.0, 4.6, 0.0, 15.0], [-1515.0, 586.0, 4.6, 0.1, 15.0], [-1508.0, 574.0, 4.0, 0.7, 14.0],
		[-1513.0, 560.0, 3.8, 1.2, 14.0], [-1525.0, 549.0, 3.8, 1.5, 15.0], [-1540.0, 541.0, 3.8, 1.5, 14.0], [-1549.5, 530.0, 4.4, 1.5, 14.0],
		[-1547.0, 514.0, 3.8, 1.5, 16.0], [-1541.0, 500.0, 3.8, 1.4, 15.0], [-1547.0, 485.0, 3.8, 0.8, 14.0], [-1556.0, 472.0, 4.0, -1.0, 15.0],
		[-1565.0, 458.0, 4.4, -2.8, 16.0], [-1576.0, 448.0, 5.0, -3.0, 16.0]]},
	{"id": 2, "p": [[-1414.0, 240.0, 6.0, 0.0, 17.0], [-1398.0, 248.0, 6.5, 0.0, 17.0], [-1381.0, 247.0, 5.5, 0.0, 18.0]]},      # ends at the low gang
	{"id": 3, "p": [[-1342.0, 203.0, 6.0, 0.0, 17.0], [-1346.0, 221.0, 6.0, 0.0, 16.0], [-1354.0, 235.0, 5.5, 0.0, 17.0]]},     # from its other end back to the axis
	{"id": 4, "p": [[-1375.0, 214.0, 5.0, 0.0, 16.0], [-1378.0, 201.0, 3.0, 0.2, 16.0], [-1371.0, 191.0, 3.8, 0.3, 15.0]]}]      # the blind end of the plateau
# steps in the rock across a lane: [name, lane, x, z, direction x, z, height] (the ground jumps up there, going in the direction)
const STUFEN := [["stufe", 0, -1554.5, 831.0, -0.52, -0.854, 2.6], ["band", 0, -1286.5, 78.5, 1.0, 0.0, 4.5],
		["gabel1_a", 1, -1526.5, 587.5, 1.0, 0.0, 1.5], ["gabel1_b", 1, -1520.5, 587.0, 1.0, 0.0, 1.5]]
# ledges to climb by: [x0, z0, x1, z1, top (absolute)] - at the band
const ABSAETZE := [[-1292.5, 70.0, -1286.0, 79.0, 688.35], [-1289.2, 65.0, -1286.0, 73.6, 689.9]]
# a low ridge between two lanes (a window: view from the upper lane down to the stream): [x, z, r, top (absolute)]
# (the second: the low edge on which the ibex goats stand at side place 5)
const FENSTER := [[-1557.5, 529.0, 11.0, 686.1], [-1516.0, 311.0, 8.5, 689.4]]
# natural slabs over the stream: [x, z, r]
const PLATTEN := [[-1582.5, 596.3, 1.8], [-1418.6, 237.2, 1.9], [-1483.8, 329.6, 1.7], [-1301.6, 81.6, 1.7]]
# a hollow in the ground for a still pool: [x, z, r, depth] - the spring of side place 3
const BECKEN := [[-1614.6, 579.2, 1.9, 0.75]]
# hidden passages the game may close (G.sperren[name] = true → nobody gets through; kit_k7_welt.gd draws the ivy): [x, z, r]
const SPERREN := {"durchgang5": [-1479.2, 353.0, 1.9], "durchgang6": [-1365.0, 212.4, 1.9]}
# rock noses and free blocks: [x, z, r] or a chain of them (taken out of the free ground)
const NASEN := [[-1428.0, 912.0, 5.5], [-1467.0, 905.0, 8.0], [-1447.0, 903.0, 5.0], [-1478.0, 877.0, 4.5], [-1488.5, 904.0, 8.0],
		[-1514.0, 911.0, 8.0], [-1498.0, 934.0, 5.5], [-1525.0, 920.5, 6.5], [-1553.0, 913.5, 6.5], [-1580.0, 911.0, 4.5], [-1561.0, 899.0, 4.5],
		[-1560.8, 544.0, 5.2], [-1574.0, 746.7, 5.0], [-1622.1, 677.9, 5.0], [-1598.4, 631.3, 5.0], [-1571.9, 603.6, 5.0], [-1579.9, 494.1, 5.0], [-1577.2, 429.4, 5.0], [-1468.2, 263.5, 5.0], [-1461.5, 248.5, 5.0], [-1430.0, 242.8, 5.0], [-1326.7, 157.5, 5.0], [-1325.8, 149.3, 5.0]]
# the stream: distance from the axis (− = left, going on), by s; the trail likewise
const BACH_Q := [[52.0, -8.5], [60.0, -6.0], [75.0, -4.6], [95.0, -4.2], [112.0, -3.2], [128.0, -3.0], [145.0, -4.2], [165.0, -5.0],
		[185.0, -7.5], [200.0, -6.0], [215.0, -4.0], [240.0, -3.4], [280.0, -3.0]]
const PFAD_Q := [[0.0, 0.0], [30.0, 0.0], [45.0, 1.5], [60.0, 2.5], [80.0, 2.8], [100.0, 2.4], [120.0, 2.8], [150.0, 2.2], [180.0, 3.5],
		[210.0, 2.5], [240.0, 2.5], [280.0, 1.5], [325.0, 2.2], [344.0, 2.2], [365.0, 2.2], [385.0, 2.2], [406.0, 2.2], [426.0, 2.2], [444.0, 2.2], [467.0, 2.2], [485.0, 2.2], [506.0, 2.2],
			[527.0, 2.2], [548.0, 2.2], [569.0, -2.2], [589.0, -2.2], [608.0, -2.2], [628.0, -2.2], [646.0, -2.2], [664.0, -2.2], [682.0, -2.2], [702.0, 2.2],
			[722.0, 2.2], [739.0, 2.2], [757.0, 2.2], [776.0, 2.2], [796.0, 2.2], [814.0, 2.2], [833.0, 2.2], [852.0, 2.2], [871.0, 2.2], [888.0, 2.2],
			[905.0, 2.2], [925.0, 2.2], [944.0, 2.2], [962.0, 2.2], [979.0, 2.2], [998.0, 2.2], [1017.0, 2.2], [1035.0, 2.2], [1052.0, 2.2], [1070.0, 2.2],
			[1086.0, 2.2], [1095.0, 0.0], [1107.0, 0.0], [1120.0, 2.2], [1136.0, 2.2], [1154.0, 2.2], [1171.0, 2.2], [1189.0, 2.2], [1207.0, 2.2], [1225.0, 2.2],
			[1243.0, 2.2], [1261.0, 2.2], [1281.0, 2.2], [1301.0, -2.4], [1321.0, 0.0], [1339.0, 0.0], [1355.0, 0.0], [1367.0, 0.0], [1378.0, 0.0], [1391.0, 0.0],
			[1407.0, -2.2], [1426.0, -2.2], [1444.0, -2.2], [1462.0, -2.2], [1480.0, -2.2], [1498.0, -2.2], [1517.0, -2.2], [1533.0, -2.2], [1550.0, -2.2], [1568.0, -2.2],
			[1585.0, -2.2], [1604.0, -2.2], [1620.0, -2.2], [1637.0, -2.2], [1654.0, -2.2], [1676.0, 0.0]]
# the first stream ends in the pool under the step and the sinkhole in the left wall: [x, z, half width of the water]
const BACH_ENDE := [[-1551.0, 846.0, 1.35], [-1555.0, 839.5, 1.9], [-1557.6, 835.6, 2.7], [-1561.5, 836.8, 1.5], [-1569.0, 840.0, 1.2]]
# the second stream, upwards from the edge of the step to its spring at the resting place (it flows the other way)
const BACH2 := [[-1559.3, 832.4, 1.3], [-1564.5, 819.0, 1.35], [-1562.0, 803.0, 1.35], [-1545.5, 783.5, 1.35], [-1535.5, 772.0, 1.35], [-1541.5, 762.0, 1.35], [-1558.0, 753.0, 1.35],
		[-1575.0, 761.5, 1.35], [-1596.0, 752.0, 1.35], [-1608.0, 731.0, 1.5], [-1624.0, 718.0, 2.2], [-1628.0, 710.0, 3.2], [-1621.5, 705.5, 3.7], [-1615.0, 702.0, 2.8], [-1615.5, 692.0, 1.6],
		[-1607.0, 680.0, 1.35], [-1612.5, 661.0, 1.35], [-1602.0, 650.0, 1.35], [-1586.0, 641.0, 1.35], [-1581.5, 621.0, 1.35], [-1585.0, 604.0, 1.35], [-1574.0, 587.0, 1.35],
		[-1557.0, 593.0, 1.35], [-1547.5, 584.0, 1.35], [-1551.0, 573.0, 1.35], [-1565.0, 565.0, 1.35], [-1574.5, 545.0, 1.5], [-1569.5, 527.0, 1.5], [-1579.5, 514.0, 1.35], [-1594.5, 499.0, 1.5],
		[-1592.0, 479.0, 1.35], [-1586.0, 463.5, 1.35], [-1583.0, 447.0, 1.35], [-1592.5, 431.0, 1.35], [-1583.0, 409.5, 1.35], [-1562.0, 403.0, 1.35], [-1549.0, 393.0, 1.35], [-1530.0, 397.0, 1.35],
		[-1513.5, 407.0, 1.35], [-1500.0, 401.0, 1.35], [-1490.0, 392.0, 1.6], [-1489.5, 376.0, 1.8], [-1486.0, 364.0, 1.5], [-1487.0, 353.0, 1.2], [-1488.0, 343.0, 1.2], [-1485.0, 331.0, 1.35], [-1474.0, 314.0, 1.35],
		[-1461.0, 303.0, 1.35], [-1457.0, 291.0, 1.35], [-1467.0, 281.5, 1.35], [-1482.5, 268.0, 1.35], [-1481.5, 248.0, 1.35], [-1465.0, 233.0, 1.35], [-1446.5, 238.0, 1.35], [-1432.0, 227.5, 1.35],
		[-1421.5, 235.0, 1.35], [-1410.0, 245.0, 1.35], [-1397.0, 251.0, 1.35], [-1382.0, 249.5, 1.5], [-1372.0, 247.0, 1.2], [-1361.0, 241.0, 1.2], [-1351.5, 236.0, 1.5], [-1342.5, 222.0, 1.35], [-1338.0, 206.0, 1.35], [-1340.5, 188.0, 1.35],
		[-1329.0, 177.0, 1.35], [-1313.5, 165.0, 1.35], [-1311.5, 146.0, 1.35], [-1325.0, 128.5, 1.35], [-1337.0, 118.0, 1.35], [-1335.5, 104.0, 1.35], [-1324.0, 94.0, 1.35], [-1322.0, 80.0, 1.35], [-1311.0, 74.0, 1.35],
		[-1296.0, 84.0, 1.35], [-1284.0, 84.5, 1.5], [-1275.0, 84.0, 1.35], [-1259.0, 78.0, 1.35], [-1248.5, 62.0, 1.35], [-1236.0, 53.5, 1.5], [-1221.0, 41.0, 2.4], [-1216.0, 38.5, 1.6]]
const BACH_W := 1.35                   # half width of the water
const WAND_K := 0.68                    # height of the walls in the valley (22.12.2026, first pictures: no sky to be seen)
const SONNE := Vector2(0.96, 0.28)     # towards the morning sun (x, z): the walls on that side are lower, the light comes in

static var pts := PackedVector2Array()  # the axis, every metre
static var ss := PackedFloat32Array()   # s at each point
static var ws := PackedFloat32Array()   # half width
static var ys := PackedFloat32Array()   # floor
static var hs := PackedFloat32Array()   # wall height
static var kreise: Array = []           # [p, r, floor y, wall height, s, lane, near step or -1] - all discs (axis, lanes, side places)
static var _grid := {}                  # Vector2i (16 m) -> indices of discs near it
static var _kach := {}                  # Vector2i (32 m) -> [D, floor] PackedFloat32Array (K + 1)²
static var bach := PackedVector2Array()
static var bach_y := PackedFloat32Array()
static var bach_w := PackedFloat32Array()     # half width of the water at each point
static var bach_2 := 0                   # from this index on: the second stream (points upwards, against its flow)
static var sperren := {}                # name out of SPERREN -> closed (true)
static var stufen_t: Array = []         # where on its lane each step is (m)
static var _ngrid := {}                 # Vector2i (16 m) -> indices of NASEN near it
static var _pgrid := {}                 # Vector2i (16 m) -> indices of the axis / trail in it
static var _pfgrid := {}
static var pfad := PackedVector2Array()
static var _bgrid := {}                 # Vector2i (8 m) -> indices of the stream within 8 … 16 m
static var _n1: FastNoiseLite
static var _n2: FastNoiseLite
static var gen_ms := 0


static func _tab(t: Array, x: float) -> float:
	if x <= float(t[0][0]):
		return float(t[0][1])
	for i in range(t.size() - 1):
		if x <= float(t[i + 1][0]):
			return lerpf(float(t[i][1]), float(t[i + 1][1]), smoothstep(0.0, 1.0, (x - float(t[i][0])) / (float(t[i + 1][0]) - float(t[i][0]))))
	return float(t[-1][1])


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
				e.append(lerpf(float(p1[v]), float(p2[v]), smoothstep(0.0, 1.0, t)))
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
	# where the steps are along their lane
	var spuren := {}
	for S in SPUREN:
		var L := []
		var t := 0.0
		for e in _linie(S["p"], 2.0):
			if not L.is_empty():
				t += Vector2(e[0], e[1]).distance_to(Vector2(L[-1][0], L[-1][1]))
			L.append(e + [t])
		spuren[int(S["id"])] = L
	for st in STUFEN:
		var o := Vector2(st[2], st[3])
		if int(st[1]) == 0:
			stufen_t.append(ss[naechst(o)])
		else:
			var bd := INF
			var bt := 0.0
			for e in spuren[int(st[1])]:
				if o.distance_to(Vector2(e[0], e[1])) < bd:
					bd = o.distance_to(Vector2(e[0], e[1]))
					bt = e[5]
			stufen_t.append(bt)
	for k in range(0, pts.size(), 2):
		kreise.append(_kreis(pts[k], ws[k], ys[k], hs[k], ss[k], 0, ss[k]))
	for L in NISCHEN:
		var i0 := naechst(Vector2(L[0][0], L[0][1]))
		for e in _linie(L, 2.0):
			kreise.append(_kreis(Vector2(e[0], e[1]), e[2], ys[i0] + float(e[3]), hs[i0] * 0.6, ss[i0], 0, ss[i0]))
	for k in range(pts.size()):                              # the floor of the axis with the steps
		for q in range(STUFEN.size()):
			if int(STUFEN[q][1]) == 0 and ss[k] > float(stufen_t[q]):
				ys[k] += float(STUFEN[q][6])
	for id in spuren:
		var L: Array = spuren[id]
		var a0 := naechst(Vector2(L[0][0], L[0][1]))
		var a1 := naechst(Vector2(L[-1][0], L[-1][1])) if id == 1 else a0        # (only lane 1 joins the axis again)
		for e in L:
			var u: float = e[5] / float(L[-1][5])
			kreise.append(_kreis(Vector2(e[0], e[1]), e[2], lerpf(ys[a0], ys[a1], u) + float(e[3]), e[4], lerpf(ss[a0], ss[a1], u), id, e[5]))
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
	for k in range(pts.size()):
		var q := quer(k)
		pfad.append(pts[k] + q * _tab(PFAD_Q, ss[k]))
		_merk(_pfgrid, pfad[-1], k)
		if ss[k] >= float(BACH_Q[0][0]) and ss[k] < 328.0:
			bach.append(pts[k] + q * (_tab(BACH_Q, ss[k]) + 0.9 * sin(ss[k] * 0.21) + 0.4 * sin(ss[k] * 0.53)))
			bach_y.append(ys[k] - 0.32)
			bach_w.append(BACH_W)
	var ende := [[bach[-1].x, bach[-1].y, BACH_W]] + BACH_ENDE
	for e in _linie(ende, 1.0).slice(1):
		bach.append(Vector2(e[0], e[1]))
		bach_y.append(ys[naechst(Vector2(-1549.0, 840.0))] - 0.45)
		bach_w.append(e[2])
	for k in range(1, bach_y.size()):                       # water never runs uphill
		bach_y[k] = minf(bach_y[k], bach_y[k - 1] - 0.004)
	bach_2 = bach.size()
	for e in _linie(BACH2, 1.0):
		var p := Vector2(e[0], e[1])
		if bach.size() - bach_2 > 4:                          # small windings of its own
			var d := (p - bach[-1]).normalized()
			p += Vector2(-d.y, d.x) * 0.45 * sin(bach.size() * 0.37) * (1.0 - smoothstep(1.6, 2.4, float(e[2])))
		bach.append(p)
		bach_w.append(e[2])
		bach_y.append(float(_form(p)[1]) - 0.42)
	for k in range(bach_2 + 1, bach_y.size()):              # going up the stream
		bach_y[k] = maxf(bach_y[k], bach_y[k - 1] + 0.003)
	for k in range(bach.size()):
		var c := Vector2i(int(floor(bach[k].x / 8.0)), int(floor(bach[k].y / 8.0)))
		for a in range(-1, 2):
			for b in range(-1, 2):
				if not _bgrid.has(c + Vector2i(a, b)):
					_bgrid[c + Vector2i(a, b)] = PackedInt32Array()
				_bgrid[c + Vector2i(a, b)].append(k)
	gen_ms = Time.get_ticks_msec() - t0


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
		if absf(t - float(stufen_t[q])) < (10.0 if spur == 0 else 3.0):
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
		return [-60.0, 680.0, 12.0, 0.0]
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
	return [D, y, h, float(kreise[bi][4]), kreise[bi][0]]


static func _boden(p: Vector2, D: float, y: float, s: float) -> float:
	"""the walkable floor: gentle bumps, a bank of soil and scree at the foot of the walls, the bed of the stream"""
	var am := smoothstep(SPALT_S - 2.0, SPALT_S + 14.0, s)
	var h := y + am * (_n1.get_noise_2d(p.x * 1.3 + 50.0, p.y * 1.3) * 0.75 + _n2.get_noise_2d(p.x * 0.8, p.y * 0.8 + 9.0) * 0.14)
	var u := 1.0 - clampf(D / 4.5, 0.0, 1.0)
	h += am * 1.25 * u * u
	var b := bach_bei(p)
	if b.x < 5.0:
		var bett := b.y - 0.38 + 0.12 * _n2.get_noise_2dv(p * 2.0)
		var k := smoothstep(BACH_W * 0.75, BACH_W + 1.9, b.x)
		for pl in PLATTEN:                                     # a slab lies over it
			if absf(p.x - pl[0]) < 4.0 and absf(p.y - pl[1]) < 4.0:
				k = maxf(k, 1.0 - smoothstep(float(pl[2]) - 0.2, float(pl[2]) + 0.7, p.distance_to(Vector2(pl[0], pl[1]))))
				h = lerpf(h, y + 0.1, k)
		h = lerpf(minf(h, bett), h, k)
	for bk in BECKEN:
		if absf(p.x - bk[0]) < 4.0 and absf(p.y - bk[1]) < 4.0:
			h -= float(bk[3]) * (1.0 - smoothstep(float(bk[2]) * 0.55, float(bk[2]) + 0.5, p.distance_to(Vector2(bk[0], bk[1]))))
	if p.x > -1300.0 and s > 1500.0:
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
	return sqrt(bd)


static func _werte(p: Vector2) -> Array:
	"""[D, floor, wall height, s] at a point"""
	var f := _form(p)
	var D: float = f[0]
	var b: float = _boden(p, maxf(D, 0.0), f[1], f[3]) if D > -6.0 else float(f[1]) + 1.2
	var h: float = f[2]
	if f.size() > 4:
		var weg := (p - (f[4] as Vector2)).normalized()
		h += _n1.get_noise_2d(p.x * 0.55, p.y * 0.55 + 300.0) * 7.0
		h -= 7.0 * maxf(0.0, weg.dot(SONNE.normalized())) * smoothstep(40.0, 60.0, float(f[3])) * smoothstep(-22.0, -10.0, D)
		if float(f[3]) > 1640.0:                              # the resting place: open to the evening sun
			h -= 11.0 * maxf(0.0, weg.dot(Vector2(-1.0, -0.12)))
	h *= lerpf(1.0, WAND_K, smoothstep(SPALT_S - 6.0, SPALT_S + 16.0, float(f[3])))   # sky over the walls also from the follow camera
	h = maxf(8.0, h)
	for w in FENSTER:
		var d := p.distance_to(Vector2(w[0], w[1]))
		if d < float(w[2]) and D < 3.0:
			h = lerpf(maxf(0.6, float(w[3]) - b), h, smoothstep(float(w[2]) * 0.55, float(w[2]), d))
	return [D, b, h, f[3]]


static func kachel(key: Vector2i) -> Array:
	"""the 32-m tile: [D, floor, wall height, s] in a (K + 1)² raster - computed when somebody first asks, then kept"""
	if not _kach.has(key):
		_kach[key] = _rechne(key)
	return _kach[key]


static func alle_kacheln() -> void:
	"""all tiles of the valley at once, on all cores (without threads - web - one after the other)"""
	var keys := []
	var R := bereich()
	for kz in range(R.position.y, R.end.y):
		for kx in range(R.position.x, R.end.x):
			if nah((kx + 0.5) * K, (kz + 0.5) * K) and not _kach.has(Vector2i(kx, kz)):
				keys.append(Vector2i(kx, kz))
	var out := []
	out.resize(keys.size())
	var g := WorkerThreadPool.add_group_task(func(i: int): out[i] = _rechne(keys[i]), keys.size(), -1, true)
	WorkerThreadPool.wait_for_group_task_completion(g)
	for i in range(keys.size()):
		_kach[keys[i]] = out[i]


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
				for q in range(4):
					e.append(lerpf(lerpf(a[q], b[q], u), lerpf(c[q], d[q], u), v))
			else:
				e = _werte(Vector2(key.x * K + i, key.y * K + j))
			A[o] = e[0]
			B[o] = e[1]
			C[o] = e[2]
			S[o] = e[3]
	return [A, B, C, S]


static func wert(x: float, z: float, was: int) -> float:
	"""bilinear from the tiles: was 0 = D, 1 = floor, 2 = wall height, 3 = s"""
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
		return 700.0
	var D := wert(x, z, 0)
	var h := wert(x, z, 1)
	if D < 0.25:
		h += minf((0.25 - D) * 7.0, wert(x, z, 2) + 0.35 * maxf(-D - 4.0, 0.0))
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
