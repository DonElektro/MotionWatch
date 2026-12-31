// Grafik «Campingplatz» (22.12.2026): Zeltstoff des neuen Firstzelts (scripts/camping_schoen.gd). Gleiche Parameter wie
// tent_wind.gdshader (wind_fx.gd setzt wind und amount): der Stoff ist an Boden und First fest und bauscht dazwischen.
// UV.x = längs (0 … 1), UV.y = Höhe (0 Boden, 1 First). Falten laufen von den Heringen zum First, dazu Nähte und Gewebe;
// die Sonne scheint leicht durch.
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/schnee_teile.gdshaderinc"

uniform vec4 color : source_color = vec4(0.9, 0.5, 0.15, 1.0);
uniform float wind = 8.0;
uniform float amount = 1.0;
uniform float tent_h = 1.5;
uniform float seed = 0.0;
uniform float fein = 1.0;
uniform float bahnen = 4.0;          // Stoffbahnen längs (Nähte)
uniform sampler2D noise_tex : repeat_enable;

varying vec3 v_aussen;               // Normale nach aussen (im Bild): die eine Dachseite ist verkehrt herum gewickelt

void vertex() {
	v_aussen = (MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	float w = clamp(wind / 45.0, 0.0, 1.8) * amount;
	float bauch = sin(clamp(UV.y, 0.0, 1.0) * 3.14159);
	float t = TIME * (2.2 + 3.5 * w) + seed;
	float s = 0.6 * sin(t + UV.x * 5.0) + 0.4 * sin(t * 1.7 + UV.x * 7.0 + seed);
	VERTEX += NORMAL * (0.3 + s * (0.25 + 0.5 * w)) * w * 0.045 * bauch;
}

void fragment() {
	vec3 c = color.rgb;
	vec3 n = NORMAL;
	if (fein > 0.5) {
		float falte = sin(UV.x * bahnen * 6.28318 * 2.0 + 1.6 * texture(noise_tex, UV * vec2(0.6, 0.15)).r);
		float k = (1.0 - UV.y) * 0.8 + 0.1;
		n = normalize(n + (VIEW_MATRIX * vec4(0.0, 0.0, falte * 0.16 * k, 0.0)).xyz);
		c *= 0.95 + 0.05 * falte * k;
		float fl = texture(noise_tex, UV * vec2(1.3, 0.9) + seed).r;
		c *= 0.9 + 0.2 * fl;                                         // ausgebleicht, leicht fleckig
		float px = fwidth(UV.x * bahnen);
		float naht = 1.0 - smoothstep(0.006, 0.006 + max(px, 0.006), abs(fract(UV.x * bahnen + 0.5) - 0.5));
		c *= 1.0 - 0.28 * naht;
		c *= mix(0.72, 1.0, smoothstep(0.0, 0.1, UV.y));               // Saum: feucht und schmutzig
	}
	float sd = schnee_deckung(CAMERA_VISIBLE_LAYERS);
	if (sd > 0.0) {                                                  // Schnee: am First liegt er, die steilen Seiten sind abgerutscht
		vec2 st = vec2(UV.x * 2.4, UV.y * 1.7) + seed;                 // m auf dem Stoff
		float sk = texture(noise_tex, st * 0.23).r * 0.75 + texture(noise_tex, st * 0.9 + 0.4).r * 0.25;     // Bögen, nicht Zacken
		float sm = smoothstep(0.0, 0.11, UV.y + (sk - 0.5) * 0.8 - mix(1.15, 0.66, sd)) * smoothstep(0.12, 0.3, (INV_VIEW_MATRIX * vec4(normalize(v_aussen), 0.0)).y) * step(dot(v_aussen, VERTEX), 0.0);
		c = mix(c, vec3(0.84, 0.87, 0.93) * (0.9 + 0.14 * sk), sm);
	}
	NORMAL = n;
	ALBEDO = c;
	BACKLIGHT = c * 0.3;
	ROUGHNESS = 0.8;
	SPECULAR = 0.25;
}
