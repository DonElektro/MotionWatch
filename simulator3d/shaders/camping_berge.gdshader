// Grafik «Campingplatz» (22.12.2026): das Land rund um den Platz bis zu den Alpen (scripts/camping_umgebung.gd) – EIN Netz.
// Vorn bewaldete Hügel mit Weiden, dahinter Voralpen, ganz hinten Schneegipfel. Farbe nach Höhe, Steilheit und Rauschen;
// die Schneegrenze (m im Netz) folgt der Jahreszeit. Dunst und Wetter kommen vom normalen Nebel der Szene.
shader_type spatial;

uniform sampler2D noise_tex : repeat_enable;
uniform float schneegrenze = 190.0;
uniform float winter = 0.0;              // 0 Sommer … 1 Winter: Wiesen und Laubwald braun
uniform float herbst = 0.0;
uniform float snow_amount = 0.0;         // Wetter «Schnee» (main.ground_mats)
uniform float wet = 0.0;

varying vec3 wp;
varying vec3 wn;

void vertex() {
	wp = VERTEX;
	wn = NORMAL;
}

void fragment() {
	float r = length(wp.xz);
	float ma = 60.0 + r * 0.12;                                      // Muster wächst mit der Entfernung
	float n1 = texture(noise_tex, wp.xz / ma * 0.45).r;
	float n2 = texture(noise_tex, vec2(wp.x + wp.z * 0.6, wp.y * 2.0 + wp.z) / ma * 2.6).r;
	vec3 nn = normalize(wn);
	float steil = 1.0 - nn.y;
	// Weiden und Wald: Wald in zusammenhängenden Flecken, mehr am Hang, bis zur Waldgrenze
	vec3 wiese = mix(vec3(0.115, 0.17, 0.05), vec3(0.2, 0.175, 0.095), max(winter, herbst * 0.5));
	vec3 wald = mix(vec3(0.026, 0.048, 0.022), vec3(0.055, 0.048, 0.034), winter * 0.5);
	wald = mix(wald, vec3(0.13, 0.07, 0.02), herbst * 0.5 * smoothstep(0.45, 0.65, n2));
	wald *= 0.7 + 0.6 * n2;
	float wk = smoothstep(0.42, 0.56, n1 + 0.7 * steil + 0.35 * (n2 - 0.5) + 0.05) * (1.0 - smoothstep(120.0, 165.0, wp.y + 40.0 * (n1 - 0.5)));
	vec3 c = mix(wiese, wald, wk);
	// Fels: steil und hoch oben, mit Bändern
	float band = texture(noise_tex, vec2(wp.y * 0.02 + n1 * 0.3, (wp.x + wp.z) * 0.0012)).r;
	vec3 fels = vec3(0.15, 0.155, 0.17) * (0.55 + 0.9 * band);
	float fk = smoothstep(115.0, 180.0, wp.y + 60.0 * (n2 - 0.5)) * smoothstep(0.12, 0.3, steil + 0.12 * (n2 - 0.5));
	c = mix(c, fels, clamp(fk, 0.0, 1.0));
	// Schnee: über der Grenze, nicht an den steilsten Stellen; Schattenhänge tiefer
	float g = schneegrenze + 70.0 * (n1 - 0.5) + 50.0 * (n2 - 0.5) + 25.0 * nn.z;
	float sk = smoothstep(g - 12.0, g + 22.0, wp.y) * (1.0 - smoothstep(0.42, 0.62, steil + 0.2 * (n2 - 0.5)));
	sk = max(sk, snow_amount * (1.0 - 0.6 * wk));
	c = mix(c, vec3(0.8, 0.83, 0.88), clamp(sk, 0.0, 1.0));
	ALBEDO = c * (1.0 - 0.25 * wet);
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
