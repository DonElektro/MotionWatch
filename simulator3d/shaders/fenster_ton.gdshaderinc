// Stil «Landschaft» im Bergtal (bergtal_stil.gd, 24.12.2026): satteres Grün NUR im Fenster des Spielers. Die Kameras von MoveEye
// sehen die Ebene 128 (main.HELPER_LAYER) nicht: für sie bleibt die Farbe genau die alte. fenster_satt = 0 (Vorgabe, alle
// anderen Orte und Kapitel): keine Änderung.
uniform float fenster_satt = 0.0;
uniform vec3 fenster_ton = vec3(1.0);

vec3 fenster_gruen(vec3 c, float k, uint ebenen) {
	if (fenster_satt <= 0.0 || (int(ebenen) & 128) == 0) {
		return c;
	}
	float l = dot(c, vec3(0.3, 0.55, 0.15));
	return mix(c, max(vec3(l) + (c - vec3(l)) * (1.0 + fenster_satt), vec3(0.0)) * mix(vec3(1.0), fenster_ton, min(fenster_satt * 2.0, 1.0)), clamp(k, 0.0, 1.0));
}
