// Reifenspuren im Kies vor der geheimen Höhle (hoehle_labor.gd _spuren, Besitzer 21.12.2026: getarnt, nur ein feines Detail).
// Kein durchgehender Streifen: einzelne dunkle Körner (fest im Gelände, ~2,5 cm), so viele, wie «staerke» × Textur × Farbe
// der Ecke (Lücken, Auslaufen) erlauben - von nah leicht dunklerer, verwischter Kies; mit der Entfernung immer weniger
// Körner, ab «sicht_fern» keine mehr. Gezeichnet im deckenden Durchgang (ein durchscheinender läge unter dem Boden des Tals).
shader_type spatial;
render_mode cull_disabled, shadows_disabled;

uniform vec4 farbe : source_color = vec4(0.3, 0.29, 0.27, 1.0);   // (sRGB: wenig dunkler als der Boden)
uniform sampler2D muster : source_color, filter_linear_mipmap, repeat_enable;
uniform float staerke = 0.25;
uniform float sicht_nah = 5.0;
uniform float sicht_fern = 14.0;
uniform float korn = 40.0;          // Körner pro Meter

float zufall(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	float a = staerke * texture(muster, UV).a * COLOR.a;
	a *= 1.0 - smoothstep(sicht_nah, sicht_fern, length(VERTEX));
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (a <= zufall(floor(w.xz * korn))) {
		discard;
	}
	ALBEDO = farbe.rgb * (0.75 + 0.5 * zufall(floor(w.xz * korn) + vec2(7.0, 3.0)));   // Körner nicht alle gleich
	ROUGHNESS = 1.0;
	SPECULAR = 0.1;
}
