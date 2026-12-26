// Nr. sim-37: ein gemeinsamer Wind für alle Pflanzen (Gras, Blumen, Farne, Büsche, Bäume, Böen-Glanz am Boden). Gesetzt nur von
// scripts/wind_fx.gd (_takt), Vorgaben in project.godot [shader_globals].
// Früher rechnete jeder Shader sin(TIME * (x + wind / 60)): änderte der Wind, sprang die Phase um TIME × Änderung - nach
// 20 Minuten bei jeder Böe um viele Umläufe. Jetzt ist der Takt aufsummiert: statt TIME * (x + k * wind) steht hier
// x * pf_t() + k * pf_w(). Nie TIME mal etwas nehmen, das sich ändert.
global uniform vec4 pflanzen_takt;   // x = Sekunden, y = Summe Wind × Zeit (km/h · s, mit Böen), z = dasselbe bis höchstens 80 km/h
global uniform vec4 pflanzen_wind;   // x = Wind mit Böen (km/h), y = Wind ohne Böen, z = Stärke (1 = normal, 0 = still), w = Blattflattern
global uniform vec2 pflanzen_weg;    // Weg der Böen über die Wiese (m)

float pf_t() {
	return pflanzen_takt.x;
}

float pf_w() {
	return pflanzen_takt.y;
}

// Stärke des Winds; «an» = der eigene Wert «wind» des Materials: 0 = diese Pflanze steht still (z. B. fürs Fernbild)
float pf_boe(float an) {
	return an > 0.0 ? pflanzen_wind.x : 0.0;
}

float pf_ruhe(float an) {
	return an > 0.0 ? pflanzen_wind.y : 0.0;
}

// die Böe an dieser Stelle (0 .. 1): eine Welle über Wiese, Büsche und Bäume; Rauschen mit k Wiederholungen pro m
vec2 pf_welle(vec2 xz, float k) {
	return (xz - pflanzen_weg) * k;
}
