// F6 (31.10.2026): tent fabric in the wind (wind_fx.gd). The fabric is held at the bottom (pegs) and at the ridge (pole):
// the slopes between billow in and out with the gusts, in strong wind they flap. Mesh: PrismMesh (y from -h/2 to h/2).
shader_type spatial;
#include "res://shaders/schnee_teile.gdshaderinc"

uniform vec4 color : source_color = vec4(0.9, 0.5, 0.15, 1.0);
uniform float wind = 8.0;          // km/h, with gusts
uniform float amount = 1.0;
uniform float tent_h = 1.5;
uniform float seed = 0.0;
uniform sampler2D noise_tex;

varying vec2 v_st;                  // m on the fabric: along the ridge, up; each side its own
varying float v_hoch;              // 0 pegs, 1 ridge

void vertex() {
	vec3 wp = MODEL_MATRIX[3].xyz;
	float f = clamp(VERTEX.y / tent_h + 0.5, 0.0, 1.0);
	v_hoch = f;
	v_st = vec2(VERTEX.z, VERTEX.y * 1.3) + seed + sign(NORMAL.x) * 0.37;
	float belly = sin(f * 3.14159);                                  // 0 at pegs and ridge, most in the middle
	float w = clamp(wind / 45.0, 0.0, 1.8) * amount;
	float g = texture(noise_tex, wp.xz * 0.05 + vec2(TIME * 0.11, TIME * 0.07)).r;
	float t = TIME * (2.2 + 3.5 * w) + seed;
	float s = 0.6 * sin(t + VERTEX.x * 2.3) + 0.4 * sin(t * 1.7 + VERTEX.z * 3.1 + seed);
	float snap = pow(abs(sin(TIME * (0.7 + 0.5 * w) + seed * 1.9)), 6.0) * step(0.7, w);  // strong wind: a slap now and then
	float d = (0.5 * g + s * (0.25 + 0.5 * w) + snap) * w * 0.045 * belly;
	VERTEX += NORMAL * d;
	NORMAL = normalize(NORMAL + vec3(cos(t + VERTEX.x * 2.3), 0.0, sin(t * 1.3 + VERTEX.z * 3.1)) * 0.25 * w * belly);
}

void fragment() {
	ALBEDO = color.rgb;
	float sd = schnee_deckung(CAMERA_VISIBLE_LAYERS);
	if (sd > 0.0) {                                                  // snow stays on the ridge, the steep sides are bare
		vec2 st = v_st;
		float sk = texture(noise_tex, st * 0.23).r * 0.75 + texture(noise_tex, st * 0.9 + 0.4).r * 0.25;     // Bögen, nicht Zacken
		float sm = smoothstep(0.0, 0.11, v_hoch + (sk - 0.5) * 0.8 - mix(1.15, 0.66, sd)) * smoothstep(0.12, 0.3, (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y);
		ALBEDO = mix(ALBEDO, vec3(0.84, 0.87, 0.93) * (0.9 + 0.14 * sk), sm);
	}
	ROUGHNESS = 0.75;
}
