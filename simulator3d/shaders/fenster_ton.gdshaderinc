// Stil «Landschaft» im Bergtal (bergtal_stil.gd, 24.12.2026): satteres Grün NUR im Fenster des Spielers. Die Kameras von MoveEye
// sehen die Ebene 128 (main.HELPER_LAYER) nicht: für sie bleibt die Farbe genau die alte. fenster_satt = 0 (Vorgabe, alle
// anderen Orte und Kapitel): keine Änderung.
uniform float fenster_satt = 0.0;          // 0 … 1: how far towards the colour of the season
uniform vec3 fenster_ton = vec3(1.0);     // that colour (linear, brightness 1): the brightness of the ground stays

vec3 fenster_gruen(vec3 c, float k, uint ebenen) {
	if (fenster_satt <= 0.0 || (int(ebenen) & 128) == 0) {
		return c;
	}
	return mix(c, dot(c, vec3(0.3, 0.55, 0.15)) * fenster_ton, clamp(k * fenster_satt, 0.0, 1.0));
}
