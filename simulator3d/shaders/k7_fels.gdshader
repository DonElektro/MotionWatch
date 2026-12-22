// Kapitel 7 (kit_k7_welt.gd): Felswand mit Moos. Alles in Weltkoordinaten (nichts gestreckt): Kalkfels von ambientCG von drei
// Seiten (nur mit RELIEF, ab «mittel»; sonst Rauschen), Schichten, dunkle Wasserstreifen, Moos auf allem, was flach liegt, in
// Fugen und am Fuss. Vertex-Farbe: r = Licht (Nischen, Gang dunkel), g = Moos-Neigung, b = nass (neben den Wasserfällen).
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
#include "res://shaders/boden_relief.gdshaderinc"
uniform vec3 tint = vec3(0.47, 0.42, 0.335);
uniform float snow_amount = 0.0;
uniform float wet = 0.0;
uniform float moos_k = 1.0;           // less moss: the slabs with a sign or fossils
uniform float lokal = 0.0;            // 1: the pattern goes with the stone (kit_k7_kulissen.gd: stones that can be moved)

varying vec3 wp;
varying vec3 wn;

float no3(vec3 p, vec3 w) {          // noise from three sides
	return texture(noise_tex, p.zy).r * w.x + texture(noise_tex, p.xz).r * w.y + texture(noise_tex, p.xy).r * w.z;
}

void vertex() {
	wp = mix((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz, VERTEX * 1.35, lokal);
	wn = normalize(mix((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz, NORMAL, lokal));
}

void fragment() {
	vec3 px = dFdx(wp);
	vec3 py = dFdy(wp);
	vec3 n = normalize(wn);
	vec3 gn = cross(px, py);                                   // the true face: crisp edges, but not every triangle
	float gl = length(gn);
	if (gl > 1e-12) {
		gn /= gl;
		gn *= dot(gn, n) < 0.0 ? -1.0 : 1.0;
		n = normalize(mix(n, gn, 0.3));
	}
	vec3 w = pow(abs(n), vec3(4.0));
	w /= w.x + w.y + w.z;
	float gross = no3(wp * 0.021, w);
	float mid = no3(wp * 0.11 + 0.3, w);
	float fein = no3(wp * 0.63 + 0.7, w);
	// strata: thin and thick beds, bent, darker joints between them
	float yy = wp.y * 0.55 + gross * 3.2 + mid * 0.7;
	float bank = texture(noise_tex, vec2(yy * 0.047, 0.37)).r;
	float fuge = smoothstep(0.42, 0.5, abs(fract(yy * 0.45) - 0.5)) * smoothstep(0.35, 0.6, mid + 0.15);
	vec3 t = tint * mix(vec3(0.72, 0.76, 0.84), vec3(1.24, 1.1, 0.9), smoothstep(0.28, 0.72, bank * 0.6 + gross * 0.4));
	t = mix(t, t * vec3(1.3, 1.02, 0.7), smoothstep(0.56, 0.74, gross) * 0.6);           // ochre stains
	vec3 dk = vec3(0.0);
	float hk = fein;
	vec3 col;
	if (relief > 0.5) {
		col = rf_rock(wp, px, py, n, 4.6, mid, t, dk, hk);
		col = t * pow(max(col / t, vec3(0.001)), vec3(0.8));
	} else {
		col = t * (0.55 + 0.9 * fein);
	}
	col *= mix(0.72, 1.2, mid);
	col *= 1.0 - 0.45 * fuge;
	// water has run down here: dark, long streaks (from above to below, thin)
	vec2 suv = abs(n.x) > abs(n.z) ? wp.zy : wp.xy;
	float streif = texture(noise_tex, suv * vec2(0.19, 0.012) + 0.13).r;
	float nass = clamp(smoothstep(0.58, 0.72, streif) * 0.55 * (1.0 - w.y) + COLOR.b, 0.0, 1.0);
	col *= mix(vec3(1.0), vec3(0.5, 0.52, 0.5), nass);
	// moss: on ledges, in the joints, hanging down from the edges, thick at the foot
	float auf = smoothstep(0.2, 0.66, n.y + (hk - 0.5) * 0.45 + (mid - 0.5) * 0.4);
	float haengt = smoothstep(0.6, 0.76, texture(noise_tex, suv * vec2(0.27, 0.05) + 0.61).r + (COLOR.g - 0.5) * 0.35 + (hk - 0.5) * 0.15);
	float fl = smoothstep(0.52, 0.68, mid * 0.55 + gross * 0.25 + fein * 0.2 + (COLOR.g - 0.5) * 0.55);
	float moos = clamp(auf * (0.75 + 0.25 * COLOR.g) + haengt * 0.7 + fl * 0.75 + fuge * 0.3, 0.0, 1.0);
	moos *= moos_k;
	moos *= mix(1.0, smoothstep(0.25, 0.55, hk + 0.25 * moos), 0.5);                       // the stones look through
	// close up: little cushions and stalks, not a smear (fades out where a pixel covers more than that)
	float pol = no3(wp * 1.9 + 0.2, w);
	float hal = no3(wp * 6.3 + 0.4, w);
	float nah = 1.0 - smoothstep(0.012, 0.05, max(length(px), length(py)));
	vec3 mc = mix(vec3(0.07, 0.115, 0.03), vec3(0.155, 0.195, 0.05), smoothstep(0.3, 0.75, fein * 0.6 + gross * 0.4)) * (0.72 + 0.6 * hk);
	mc *= mix(1.0, 0.35 + 0.75 * smoothstep(0.25, 0.7, pol) + 0.6 * smoothstep(0.35, 0.75, hal), 0.35 + 0.65 * nah);
	col = mix(col, mc, moos * 0.92);
	col *= mix(0.6, 1.08, smoothstep(0.1, 0.75, hk));
	col *= COLOR.r;
	col = mix(col, vec3(0.9, 0.92, 0.95), snow_amount * smoothstep(0.4, 0.8, n.y));
	dk += (vec3(pol, hal, no3(wp * 5.1 + 0.8, w)) - 0.5) * 1.5 * moos * nah;
	vec3 nw = normalize(n + dk * (1.25 - 0.6 * moos) + vec3(0.0, 0.12, 0.0));
	if (lokal > 0.5) {
		nw = (MODEL_MATRIX * vec4(nw, 0.0)).xyz;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALBEDO = clamp(col, 0.0, 0.62) * (1.0 - 0.3 * wet);
	ROUGHNESS = mix(0.93, 0.38, max(nass * 0.8, wet));
	SPECULAR = 0.3;
	AO = mix(0.45, 1.0, COLOR.r);
	AO_LIGHT_AFFECT = 0.0;
}
