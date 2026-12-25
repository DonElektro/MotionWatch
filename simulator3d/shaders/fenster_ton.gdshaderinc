// Stil «Landschaft» im Bergtal (bergtal_stil.gd, 24.12.2026): satteres Grün NUR im Fenster des Spielers. Die Kameras von MoveEye
// sehen die Ebene 128 (main.HELPER_LAYER) nicht: für sie bleibt die Farbe genau die alte. fenster_satt = 0 (Vorgabe, alle
// anderen Orte und Kapitel): keine Änderung.
// 128 = Fenster (main.HELPER_LAYER), 1024 = gespeichertes Foto des Fotomodus (main.FOTO_LAYER)
const int FENSTER_EBENEN = 1152;
uniform float fenster_satt = 0.0;          // 0 … 1: how far towards the colour of the season
uniform vec3 fenster_ton = vec3(1.0);     // that colour (linear, brightness 1): the brightness of the ground stays

vec3 fenster_gruen(vec3 c, float k, uint ebenen) {
	if (fenster_satt <= 0.0 || (int(ebenen) & FENSTER_EBENEN) == 0) {
		return c;
	}
	float l = dot(c, vec3(0.3, 0.55, 0.15));
	// (without the mirrored sky dark ground - the bare pass at the Hospiz - was almost black: lifted a little)
	float hell = mix(1.0, clamp(pow(max(0.14 / max(l, 0.004), 1.0), 0.75), 1.0, 5.0), clamp(k * fenster_satt * 2.0, 0.0, 1.0));
	return mix(c, l * fenster_ton, clamp(k * fenster_satt, 0.0, 1.0)) * hell;
}

float fenster_matt(float glanz, uint ebenen) {
	// grass does not mirror the bright sky (it made the meadow bluish grey) - as in Kapitel 1 to 5
	return (fenster_satt <= 0.0 || (int(ebenen) & FENSTER_EBENEN) == 0) ? glanz : glanz * (1.0 - 0.85 * min(fenster_satt * 2.0, 1.0));
}
