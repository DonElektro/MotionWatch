// Wasserfall (grafik_natur.gd, «5 Wasser», 21.12.2026; nicht in Lite): Wasserfäden fallen (schneller nach unten), dazwischen
// ein dünner Schleier, die Ränder ausgefranst, unten weisse Gischt. QuadMesh: UV 0 … 1, v = 0 oben. Winter: Eisfall (still).
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;

uniform sampler2D faden_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform vec2 groesse = vec2(2.0, 20.0);                  // Breite, Höhe in m
uniform float winter = 0.0;
uniform float v_meter = 0.0;                             // 1 = UV.y ist schon in m (Tuffwasserfall)

void fragment() {
	vec2 uv = vec2(UV.x, v_meter > 0.5 ? clamp(UV.y / groesse.y, 0.0, 1.0) : UV.y);
	vec2 p = uv * groesse;
	float fall = sqrt(uv.y);                              // schneller weiter unten
	float t = winter > 0.5 ? 0.0 : TIME;
	float y1 = (p.y - t * 7.0) * 0.045;
	float y2 = (p.y - t * 10.5) * 0.07;
	float s1 = texture(faden_tex, vec2(p.x * 0.38, y1)).r;
	float s2 = texture(faden_tex, vec2(p.x * 0.95 + 0.3, y2)).r;
	float s3 = texture(noise_tex, vec2(p.x * 0.6, (p.y - t * 8.0) * 0.12)).r;
	float strand = s1 * 0.5 + s2 * 0.35 + s3 * 0.15;
	// Rand ausgefranst (wandert mit)
	float rag = texture(noise_tex, vec2(uv.y * 3.0 - t * 0.6, 0.31)).r * 0.22;
	float ex = smoothstep(0.0, 0.14 + rag, uv.x) * smoothstep(1.0, 0.86 - rag, uv.x);
	float top = smoothstep(0.0, 0.04, uv.y);
	float mist = smoothstep(0.72, 1.0, uv.y);
	float a = smoothstep(0.22, 0.55, strand) * 0.7 + 0.28 + mist * 0.3;
	a *= ex * top * (1.0 - smoothstep(0.96, 1.0, uv.y) * 0.6);
	vec3 c = mix(vec3(0.6, 0.68, 0.7), vec3(0.95, 0.97, 0.98), clamp(smoothstep(0.25, 0.6, strand) * (0.7 + 0.3 * fall) + mist * 0.5, 0.0, 1.0));
	if (winter > 0.5) {
		c = mix(vec3(0.7, 0.8, 0.86), vec3(0.9, 0.94, 0.97), strand);
		a = ex * top;
	}
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0);
	// Wölbung der Fäden: Licht von der Seite
	float dx = texture(faden_tex, vec2(p.x * 0.38 + 0.02, y1)).r - s1;
	NORMAL_MAP = normalize(vec3(-dx * 6.0, 0.0, 1.0)) * 0.5 + 0.5;
	ROUGHNESS = 0.35;
	SPECULAR = 0.4;
}
