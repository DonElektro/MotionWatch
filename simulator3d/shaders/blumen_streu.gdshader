// Grafik Schritt 4 «Streuobjekte» (boden_streu.gd, boden_nah.gd): Büschel aus Alpenblumen - Vertex-Farbe (sRGB), Alpha = Höhe
// über dem Boden (die Blüten wiegen im Wind, der Fuss steht still). Beidseitig (dünne Stängel, Blütenblätter). Am Rand der
// Sichtweite werden die Büschel einzeln kleiner (wie die Grasbüschel, halme_nah.gdshader).
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/pflanzen_wind.gdshaderinc"
#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D noise_tex : repeat_enable;
uniform float wind = 3.0;
uniform float gust_amt = 0.0;
uniform vec2 dir = vec2(0.8, 0.6);
uniform float fade_far = 40.0;
uniform float snow_amount = 0.0;
uniform float wet = 0.0;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float h = COLOR.a;
	float rnd = fract(sin(dot(w.xz, vec2(12.9898, 78.233))) * 43758.5453);
	float th = smoothstep(fade_far - 18.0, fade_far, length(w - CAMERA_POSITION_WORLD));
	VERTEX *= smoothstep(th * 1.25 - 0.2, th * 1.25 + 0.0001, rnd * 0.95 + 0.05);
	float s = sin(1.6 * pf_t() + 0.04 * pf_w() + w.x * 0.7 + w.z * 0.5) * (0.02 + 0.004 * pf_ruhe(wind)) * h * 4.0 * pflanzen_wind.z;
	VERTEX.x += s;
	VERTEX.z += s * 0.6;
	float sd = schnee_deckung(CAMERA_VISIBLE_LAYERS);
	if (sd > 0.0) {                        // Schnee: einzeln darunter verschwinden
		VERTEX *= 1.0 - smoothstep(rnd * 0.45, rnd * 0.45 + 0.5, sd);
	}
}

void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;                 // both sides lit like the ground
	}
	ALBEDO = mix(c, vec3(0.9, 0.92, 0.95), snow_amount * 0.8) * (1.0 - 0.2 * wet);
	ROUGHNESS = 0.75;
}
