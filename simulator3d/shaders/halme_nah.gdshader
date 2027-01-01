// Grafik Schritt 4 «Streuobjekte», Nahfeld (boden_nah.gd): Grasbüschel um die Kamera im Bergtal - gekreuzte Flächen mit der
// Halm-Textur (texturen/boden_halme.png, selbst gezeichnet: werkzeuge/boden_halme.py; nur Helligkeit und Form). Farbe = Farbe
// des Bodens an der Stelle (Farbe der Instanz = Zonen-Farbe, sRGB) × Jahreszeit × dieselben Flecken wie
// bergtal_boden.gdshader (üppig / trocken), unten dunkel (zwischen den Halmen), Spitzen heller und trockener. Ecken-Farbe:
// rgb = Helligkeit, a = Höhe im Büschel. Beleuchtet wie der Boden darunter (Normale = Boden, beide Seiten gleich). Am Rand
// der Sichtweite werden die Büschel einzeln kleiner (kein Strich).
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/pflanzen_wind.gdshaderinc"
#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D noise_tex : repeat_enable;
uniform sampler2D t_halme : source_color, filter_linear_mipmap, repeat_disable;
uniform mat4 tal_inv;                   // Welt -> Tal-Koordinaten (das Flecken-Muster des Bodens)
uniform vec3 grass_tint = vec3(1.0);
uniform float fade_far = 40.0;
uniform float wind = 3.0;               // km/h
uniform float gust_amt = 0.0;
uniform vec2 dir = vec2(0.8, 0.6);
uniform float snow_amount = 0.0;
uniform float wet = 0.0;
#include "res://shaders/fenster_ton.gdshaderinc"

varying float hk;
varying float dry;
varying float v_gust;
varying float rnd;
varying float far_k;

void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	hk = COLOR.a;
	rnd = fract(sin(dot(o.xz, vec2(12.9898, 78.233))) * 43758.5453);
	// near every tuft stands; from 10 m on they thin out (about a third at 24 m), the last ones shrink away at fade_far
	float cd = length(o - CAMERA_POSITION_WORLD);
	float th = 0.5 * smoothstep(12.0, 26.0, cd) + 0.5 * smoothstep(fade_far - 12.0, fade_far, cd);
	far_k = smoothstep(8.0, 26.0, cd);
	float big = 1.0 + 0.5 * smoothstep(10.0, 24.0, cd);                          // the ones that stay: wider (same cover)
	VERTEX *= smoothstep(th * 1.25 - 0.2, th * 1.25 + 0.0001, rnd * 0.95 + 0.05) * vec3(big, 1.0, big);
	// wind: the tips sway, gusts lean them (the same wave as gras_halme.gdshader / foliage)
	float wd = pf_ruhe(wind);
	float st = pflanzen_wind.z;
	float s = sin(1.6 * pf_t() + pf_w() / 30.0 + o.x * 0.45 + o.z * 0.3) + 0.35 * sin(4.1 * pf_t() + o.x * 2.0);
	vec3 bend = vec3(s * 0.09, 0.0, s * 0.04) * (0.1 + wd / 45.0) * hk * st;
	v_gust = 0.0;
	if (gust_amt > 0.0) {
		float g = smoothstep(0.3, 0.8, textureLod(noise_tex, pf_welle(o.xz, 0.02), 0.0).r);
		bend = bend * (1.0 - 0.4 * gust_amt) + vec3(dir.x, 0.0, dir.y) * (0.25 + 1.2 * g) * (0.08 + wd / 40.0) * 0.12 * hk * gust_amt * st;
		v_gust = g * gust_amt * clamp(wd / 25.0, 0.0, 1.0) * st;
	}
	mat3 mb = mat3(MODEL_MATRIX);
	VERTEX += (transpose(mb) * bend) / max(dot(mb[0], mb[0]), 0.0001);
	// the patches of the meadow (bergtal_boden.gdshader «dry»)
	vec2 vx = (tal_inv * vec4(o, 1.0)).xz;
	float rn = textureLod(noise_tex, vx * 0.009 + 0.71, 0.0).r;
	float k2 = textureLod(noise_tex, vx * 0.0031 + 0.37, 0.0).r;
	float mid = textureLod(noise_tex, vx * 0.06, 0.0).r;
	dry = smoothstep(0.32, 0.7, rn * 0.55 + k2 * 0.45 + 0.35 * (mid - 0.5));
	float sd = schnee_deckung(CAMERA_VISIBLE_LAYERS);
	if (sd > 0.0) {                        // Schnee: die Büschel verschwinden einzeln, ein paar Spitzen schauen länger heraus
		VERTEX *= 1.0 - smoothstep(rnd * 0.45, rnd * 0.45 + 0.5, sd);
	}
}

void fragment() {
	// (thin blades: in the small mip levels their alpha melts to about 0.3 - with a high threshold whole tufts fell away
	// to a few spikes a few metres off; a low threshold keeps the tuft full, from afar it reads as a soft bush of grass)
	vec4 t = texture(t_halme, UV, -1.0);
	float h = 1.0 - UV.y;                                                        // height in the tuft
	vec3 c = pow(COLOR.rgb, vec3(2.2)) * grass_tint;
	c *= mix(vec3(0.78, 0.9, 0.78), vec3(1.2, 1.08, 0.72), dry);
	c *= t.rgb / vec3(0.55, 0.56, 0.36);                                         // (÷ the mean of the blades: only their differences)
	c = mix(c, vec3(dot(c, vec3(0.3, 0.55, 0.15))) * vec3(1.0, 1.04, 0.72), 0.32) * 0.86;   // meadow green is greyish (like the photos on the ground)
	c *= mix(mix(0.62, 0.95, far_k), mix(1.2, 1.05, far_k), smoothstep(0.0, 0.8, h));   // dark between the blades, light tips (from afar: even, like the ground)
	c = mix(c, c * vec3(1.25, 1.14, 0.72), h * h * (0.25 + 0.4 * dry) + 0.3 * (rnd - 0.5) * h);   // dry, yellowish tips
	c *= 1.0 + 0.12 * v_gust * h;
	c = fenster_gruen(c, 0.6, CAMERA_VISIBLE_LAYERS);                            // (only the window of the player, bergtal_stil.gd)
	c = mix(c, vec3(0.9, 0.92, 0.95), snow_amount * smoothstep(0.1, 0.6, h + 0.3));
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;                                                        // both sides lit like the ground
	}
	ALBEDO = clamp(c, 0.0, 1.0) * (1.0 - 0.25 * wet);
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = 0.13;
	ROUGHNESS = mix(0.8, 0.45, wet);
	SPECULAR = fenster_matt(0.2, CAMERA_VISIBLE_LAYERS);
}
