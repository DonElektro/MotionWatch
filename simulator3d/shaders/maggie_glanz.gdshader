// Lichtpunkt in Maggies Augen und auf der Nase (Sim 3.113.0 «Maggie echter», maggie_modell.gd): zweiter Durchgang
// über dem Material, addiert eine kleine Spiegelung des hellen Himmels (oben, leicht seitlich, im Blickraum fest) -
// so glänzen die Augen auch im Schatten und bei Nacht nur schwach (Umgebungslicht).
shader_type spatial;
render_mode blend_add, unshaded, cull_back, depth_draw_never, shadows_disabled;

uniform float staerke = 1.0;
uniform float schaerfe = 140.0;    // je grösser, desto kleiner der Punkt

void fragment() {
	vec3 r = reflect(-VIEW, NORMAL);
	vec3 l = normalize(vec3(-0.35, 0.75, 0.55));   // Richtung des Himmelslichts im Blickraum
	float g = pow(max(dot(r, l), 0.0), schaerfe);
	float f = 0.04 + 0.96 * pow(1.0 - max(dot(NORMAL, VIEW), 0.0), 5.0);
	ALBEDO = vec3(1.0, 0.99, 0.96) * (g * 1.6 + f * 0.08) * staerke;
}
