// Grafik Schritt 4 «Streuobjekte» (boden_streu.gd): Felsbrocken, Kalkblöcke und Geröll im Bergtal. Kalkfels von ambientCG
// (texturen/boden_fels*.jpg) von drei Seiten in Weltkoordinaten (jeder Stein sieht anders aus), getönt mit der Farbe des
// Gesteins (tint), Flechten und Moos oben, dunkler Fuss (Erde, Feuchte; Vertex-Farbe r), Schnee oben im Winter, nass im Regen.
shader_type spatial;
render_mode cull_back;

#define RELIEF
#include "res://shaders/boden_relief.gdshaderinc"
uniform vec4 tint : source_color = vec4(0.55, 0.54, 0.5, 1.0);
uniform sampler2D noise_tex : repeat_enable;
uniform float snow = 0.0;          // season (winter)
uniform float snow_amount = 0.0;   // weather (main.ground_mats)
uniform float wet = 0.0;
uniform float moss_k = 0.5;             // how much moss (big rocks 0.5, the small stones of the Geröll 0.15)

varying vec3 wp;
varying vec3 wn;
varying float foot;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	foot = COLOR.r;
}

void fragment() {
	vec3 n = normalize(wn);
	vec3 px = dFdx(wp);
	vec3 py = dFdy(wp);
	float nz = texture(noise_tex, wp.xz * 0.31 + wp.y * 0.07).r;
	float nz2 = texture(noise_tex, wp.xz * 1.7 + wp.y * 0.5).r;
	vec3 dk;
	float hk;
	// (the sun at noon is strong here: stone brighter than about 0.3 burns out to white - so the tint is kept dark and the
	// contrast of the photo, of which a small stone sees only one light or dark spot, is halved)
	vec3 tn = tint.rgb * (0.64 + 0.2 * nz);
	vec3 col = rf_rock(wp, px, py, n, 2.2, nz, tn, dk, hk);
	col = min(tn * pow(max(col / tn, vec3(0.001)), vec3(0.55)), vec3(0.36));
	// lichen (grey-green, yellow) in spots on the sides, moss on the top
	float lich = smoothstep(0.58, 0.72, nz2 + 0.2 * hk) * (1.0 - snow);
	col = mix(col, mix(vec3(0.46, 0.47, 0.38), vec3(0.5, 0.48, 0.3), smoothstep(0.4, 0.7, nz)) * (0.8 + 0.4 * hk), lich * 0.3);
	// moss: only in patches, on the top and the side away from the sun (north), more on big rocks (moss_k)
	float up = smoothstep(0.55, 0.9, n.y * 0.7 - n.z * 0.5 + (hk - 0.5) * 0.5) * smoothstep(0.5, 0.68, nz) * (1.0 - snow);
	col = mix(col, vec3(0.16, 0.2, 0.08) * (0.7 + 0.6 * nz2), up * moss_k);
	// the foot: earth, damp, in the shade of the grass
	col *= mix(0.68, 1.0, smoothstep(0.0, 1.0, foot));
	col = mix(col, vec3(0.13, 0.11, 0.08), (1.0 - smoothstep(0.0, 0.5, foot)) * 0.3);
	col *= mix(0.72, 1.08, smoothstep(0.15, 0.8, hk));                        // dark in the cracks
	// snow on the top
	float sk = max(snow, snow_amount) * smoothstep(0.35, 0.7, n.y + (nz - 0.5) * 0.3);
	col = mix(col, vec3(0.9, 0.92, 0.95), sk);
	// (the normal bent a little upwards: the sides get some of the light of the sky and of the bright ground around - with
	// the sun high and little ambient light the stones stood black on the light scree)
	vec3 nw = normalize(n + vec3(0.0, 0.4, 0.0) + dk * 1.4 * (1.0 - sk));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALBEDO = clamp(col, 0.0, 1.0) * (1.0 - 0.4 * wet);
	ROUGHNESS = mix(0.92, 0.45, wet) - 0.1 * sk;
}
