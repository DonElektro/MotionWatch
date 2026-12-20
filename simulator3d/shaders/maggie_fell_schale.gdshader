// Maggies Fell in der Silhouette (Sim 3.113.0 «Maggie echter», maggie_modell.gd fell_schalen): eine von 3 Schalen
// über der Haut. Kurze Haare (Jack Russell, glatthaarig ≈ 1 cm) als Rauschen auf der Ruhelage (UV / UV2.x, klebt am
// Fell); je höher die Schicht, desto weniger Haare. Farbe wie maggie_fell.gdshader (Maske im Vertex-Alpha).
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx, shadows_disabled;

uniform float schicht = 0.33;      // 0 … 1: Höhe dieser Schale
uniform float laenge = 0.075;      // Modell-Einheiten (1 ≈ 13 cm): 0.075 ≈ 1 cm
uniform float dichte = 190.0;      // Haare pro Modell-Einheit
uniform vec3 weiss = vec3(0.9, 0.885, 0.85);
uniform float kante_unruhe = 0.15;

varying vec3 rest;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float vnoise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	rest = vec3(UV.x, UV.y, UV2.x);
	// Haare legen sich nach hinten / unten (Strich): oben etwas mehr zur Seite als nach aussen
	VERTEX += NORMAL * laenge * schicht;
	VERTEX.y -= laenge * 0.15 * schicht * schicht;
}

void fragment() {
	float h = hash(floor(rest * dichte));                  // ein Haar je Zelle
	float d = length(fract(rest * dichte) - 0.5);           // Abstand zur Mitte des Haars
	float fern = smoothstep(0.35, 0.9, length(fwidth(rest)) * dichte);
	if (h < schicht * 0.85 + 0.12 || d > 0.55 - schicht * 0.25 || fern > 0.5) {
		discard;
	}
	vec3 pr = rest;
	float r = vnoise(pr * 7.0) * 0.6 + vnoise(pr * 19.0 + 3.7) * 0.4;
	float t = COLOR.a + (r - 0.5) * kante_unruhe;
	float m = smoothstep(0.47, 0.53, t);
	vec3 base = mix(weiss, COLOR.rgb, m);
	ALBEDO = base * mix(0.9, 1.0, schicht);               // unten im Fell etwas dunkler
	ROUGHNESS = 0.85;
	SPECULAR = 0.25;
}
