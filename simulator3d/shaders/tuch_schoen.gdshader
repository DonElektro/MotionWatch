// Grafik «Campingplatz» (22.12.2026): Fahne und Wäsche (scripts/camping_schoen.gd). Bewegung und Parameter wie cloth.gdshader,
// dazu Schatten in den Wellen, Saum und Form: 0 = Tuch, 1 = T-Shirt, 2 = Hose, 3 = Fahne mit Schweizerkreuz, 4 = Badetuch.
shader_type spatial;
render_mode cull_disabled;

uniform vec4 color : source_color = vec4(0.8, 0.1, 0.1, 1.0);
uniform float wind = 10.0;
uniform float seed = 0.0;
uniform float hang = 0.0;
uniform float phase = -1.0;
uniform int form = 0;
uniform float seiten = 1.5;          // Breite / Höhe

varying float welle;

void vertex() {
	float w = clamp(wind / 50.0, 0.05, 1.6);
	float f = mix(UV.x, 1.0 - UV.y, hang);            // Wäsche ist gedreht (scenes.laundry): UV.y = 1 oben an der Leine
	float t1 = phase >= 0.0 ? phase * 2.0 : TIME * (2.0 + 3.0 * w);
	float t2 = phase >= 0.0 ? phase * 2.55 : TIME * (5.1 + 2.0 * w);
	float s = sin(t1 + f * 5.0 + seed) + 0.5 * sin(t2 + f * 9.0 + seed * 1.7);
	VERTEX.z += s * 0.09 * w * f;
	VERTEX.x += mix(0.0, sin(TIME * 1.3 + seed) * 0.12 * w * f, hang);
	welle = cos(t1 + f * 5.0 + seed) * f;
	NORMAL = normalize(NORMAL + mix(vec3(-0.6, 0.0, 0.0), vec3(0.0, 0.35, 0.0), hang) * welle);
}

void fragment() {
	vec2 u = vec2(UV.x, mix(UV.y, 1.0 - UV.y, hang)); // u.y = 0 oben
	vec3 c = color.rgb;
	float x = abs(u.x - 0.5);
	if (form == 1) {                                                // T-Shirt: Ärmel oben, Halsausschnitt
		float rumpf = 0.33;
		if (x > rumpf && u.y > 0.36 - (x - rumpf) * 0.5) {
			discard;
		}
		if (length(vec2(x * 1.3, u.y)) < 0.12) {
			discard;
		}
		c *= 1.0 - 0.2 * smoothstep(0.02, 0.0, abs(x - rumpf)) * step(u.y, 0.36);
	} else if (form == 2) {                                         // Hose: zwei Beine
		if (x < 0.05 * smoothstep(0.3, 0.45, u.y) || x > 0.42) {
			discard;
		}
		c *= 1.0 - 0.25 * step(u.y, 0.07);
	} else if (form == 3) {                                         // Schweizerkreuz in der Mitte
		vec2 q = abs(vec2((u.x - 0.5) * seiten, u.y - 0.5));
		if (max(q.x, q.y) < 0.31 && min(q.x, q.y) < 0.095) {
			c = vec3(0.86);
		}
	} else if (form == 4) {
		c = mix(c, vec3(0.85), step(0.5, fract(u.y * 5.0)) * 0.7);
	}
	c *= 0.9 + 0.1 * sin(u.x * 20.0 + seed) * hang + 0.08 * welle;
	float rand = min(min(u.x, 1.0 - u.x), min(u.y, 1.0 - u.y));
	c *= form == 1 || form == 2 ? 1.0 : 0.85 + 0.15 * smoothstep(0.012, 0.022, rand);
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ALBEDO = c;
	BACKLIGHT = c * 0.25;
	ROUGHNESS = 0.92;
	SPECULAR = 0.2;
}
