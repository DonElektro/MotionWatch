// Grafik «Campingplatz» (22.12.2026): Berge in Lite / «einfach» (scripts/camping_umgebung.gd). Gleiche Regeln wie
// camping_berge.gdshader, aber die Farbe wird nur pro Eckpunkt gerechnet: im Bildpunkt keine einzige Textur-Abfrage.
shader_type spatial;
render_mode specular_disabled;

uniform sampler2D noise_tex : repeat_enable;
uniform float schneegrenze = 190.0;
uniform float winter = 0.0;
uniform float herbst = 0.0;
uniform float snow_amount = 0.0;

varying vec3 farbe;

void vertex() {
	float r = length(VERTEX.xz);
	float n1 = textureLod(noise_tex, VERTEX.xz / (60.0 + r * 0.12) * 0.45, 0.0).r;
	float steil = 1.0 - NORMAL.y;
	vec3 wiese = mix(vec3(0.115, 0.17, 0.05), vec3(0.2, 0.175, 0.095), max(winter, herbst * 0.5));
	vec3 wald = mix(vec3(0.026, 0.048, 0.022), vec3(0.08, 0.055, 0.03), max(winter, herbst) * 0.5);
	float wk = smoothstep(0.42, 0.56, n1 + 0.7 * steil + 0.05) * (1.0 - smoothstep(120.0, 165.0, VERTEX.y));
	vec3 c = mix(wiese, wald, wk);
	c = mix(c, vec3(0.15, 0.155, 0.17), smoothstep(115.0, 180.0, VERTEX.y) * smoothstep(0.12, 0.3, steil));
	float g = schneegrenze + 70.0 * (n1 - 0.5) + 25.0 * NORMAL.z;
	float sk = smoothstep(g - 12.0, g + 22.0, VERTEX.y) * (1.0 - smoothstep(0.42, 0.62, steil));
	farbe = mix(c, vec3(0.8, 0.83, 0.88), clamp(max(sk, snow_amount * (1.0 - 0.6 * wk)), 0.0, 1.0));
}

void fragment() {
	ALBEDO = farbe;
	ROUGHNESS = 1.0;
}
