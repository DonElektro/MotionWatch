// Fell der Tiere aus tier_modell.gd HOF (haeuser-3, Punkt 5; Modelle aus werkzeuge/tier_hof.py): wie maggie_fell.gdshader, dazu
//   wolle   = lockige Wolle dort, wo UV2.y (0 … 0.4, Wärme-Klasse bleibt «Fell») Wolle sagt: kleine runde Löckchen in Farbe und Normale
//   flecken = feine, scharfe Flecken; wie dicht, steht im Vertex-Alpha (0 = keine)
//   kante   = Flecken der Kuh als Maske im Vertex-Alpha (1 = Fleck, 0 = weiss), zuerst umgefärbt, dann mit scharfem Rand gemischt
//   infrarot = Nacht mit Infrarot-Licht (tier_modell.gd), nur in den Kopf-Kameras von MoveEye: unter 850 nm wirft Fell viel mehr
//             Licht zurück als im Sichtbaren, die Farbe zählt kaum. Mittlere Helligkeit wie die Grundform (ir_ziel), Muster schwach.
//             Die Kopf-Kameras sehen nur EINE der Gehäuse-Ebenen 256 / 512 (die eigene fehlt), das Fenster und alle anderen beide.
// Die Ruhelage steht in UV / UV2.x: Löckchen und Flecken kleben am Fell.
shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform float fein = 1.0;          // 0 = ohne Haarstruktur
uniform float haar = 63.0;         // Haare pro Modell-Einheit quer zum Strich
uniform float relief = 0.0012;     // m
uniform float rand = 0.3;
uniform float bein_y = 1.35;
uniform float umfaerben = 0.0;     // Farbschlag nach der Helligkeit
uniform vec3 f_dunkel = vec3(0.02);
uniform vec3 f_mittel = vec3(0.2);
uniform vec3 f_hell = vec3(0.7);
uniform float hell_ref = 0.5;
uniform float wolle = 0.0;         // 1 = Löckchen an
uniform float locken = 15.0;       // Löckchen pro Modell-Einheit
uniform float wolle_tief = 0.007;  // m: Höhe der Löckchen für die Normale
uniform float flecken = 0.0;       // Flecken pro Modell-Einheit (0 = aus)
uniform vec3 f_fleck = vec3(0.045, 0.03, 0.02);

uniform float infrarot = 0.0;
uniform float ir_ziel = 0.3;       // mittlere Helligkeit (linear) im Infrarot-Bild
uniform float kante = 0.0;
uniform vec3 weiss = vec3(0.72, 0.70, 0.66);
uniform float kante_unruhe = 0.15;

varying vec3 rest;
varying float w_wolle;

float hash(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.1, 0.2, 0.3));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

vec3 hash3(vec3 p) {
	return vec3(hash(p), hash(p + 31.7), hash(p + 71.3));
}

float vnoise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Abstand zum nächsten Zellpunkt
float zelle(vec3 q, float streu) {
	vec3 i = floor(q);
	float best = 9.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			for (int z = -1; z <= 1; z++) {
				vec3 c = i + vec3(float(x), float(y), float(z));
				vec3 d = c + 0.5 + (hash3(c) - 0.5) * streu - q;
				best = min(best, dot(d, d));
			}
		}
	}
	return sqrt(best);
}

void vertex() {
	rest = vec3(UV.x, UV.y, UV2.x);
	w_wolle = clamp(UV2.y * 2.5, 0.0, 1.0) * (1.0 - step(0.5, UV2.y));
}

void fragment() {
	vec3 base = COLOR.rgb;
	float fw = length(fwidth(rest));
	if (umfaerben > 0.0) {
		float l = clamp(dot(base, vec3(0.2126, 0.7152, 0.0722)) / hell_ref, 0.0, 1.0);
		vec3 g = l < 0.5 ? mix(f_dunkel, f_mittel, l * 2.0) : mix(f_mittel, f_hell, l * 2.0 - 1.0);
		base = mix(base, g, umfaerben * (kante > 0.0 ? 1.0 : COLOR.a));
	}
	if (kante > 0.0) {
		float t = COLOR.a;
		if (abs(t - 0.5) < kante_unruhe * 0.5 + 0.02) {          // (nur am Rand rechnen)
			t += (vnoise(rest * 7.0) * 0.6 + vnoise(rest * 19.0 + 3.7) * 0.4 - 0.5) * kante_unruhe;
		}
		float kb = max(fwidth(t) * 0.75, 0.015);
		base = mix(weiss, base, smoothstep(0.5 - kb, 0.5 + kb, t));
	}
	if (flecken > 0.0 && COLOR.a > 0.02) {
		vec3 q = rest * vec3(1.0, 1.0, 0.78) * flecken;
		q += (vec3(vnoise(rest * 11.0), vnoise(rest * 11.0 + 5.0), vnoise(rest * 11.0 + 9.0)) - 0.5) * 0.5;
		float d = zelle(q, 0.75) + (vnoise(rest * 38.0) - 0.5) * 0.10;
		float r = 0.33 * COLOR.a;
		float w = max(fw * flecken * 0.7, 0.045);
		base = mix(base, f_fleck, (1.0 - smoothstep(r - w, r + w, d)) * 0.88);
	}
	vec3 p = rest;
	float leg = smoothstep(bein_y, bein_y - 0.25, p.y);
	vec3 q2 = mix(vec3(p.x * haar, p.y * haar, p.z * haar * 0.18), vec3(p.x * haar, p.y * haar * 0.18, p.z * haar), leg);
	float k = fein * (1.0 - smoothstep(0.4, 1.2, fw * haar));
	float n = 0.5;
	if (k > 0.001) {                                         // in der Ferne sieht man keine Haare: nichts rechnen
		n = vnoise(q2) * 0.65 + vnoise(q2 * 2.13 + 7.1) * 0.35;
	}
	float ww = wolle * w_wolle;
	float kw = ww * (1.0 - smoothstep(0.35, 1.0, fw * locken));
	float hoehe = n * relief * k * (1.0 - ww);
	base *= 1.0 + (n - 0.5) * 0.12 * k * (1.0 - ww);
	if (kw > 0.01) {
		// Löckchen: runde Kuppen, darin eine Windung; in der Ferne weich ausgeblendet
		vec3 v = rest * locken + (vec3(vnoise(rest * 9.0), vnoise(rest * 9.0 + 4.0), vnoise(rest * 9.0 + 8.0)) - 0.5) * 0.9;
		float d = zelle(v, 0.8);
		float kuppe = 1.0 - smoothstep(0.1, 0.85, d);
		float ring = 0.5 + 0.5 * cos(d * 15.0);
		float h = kuppe * 0.8 + ring * 0.2 * kuppe;
		hoehe += h * wolle_tief * kw;
		base *= mix(1.0, 0.70 + 0.42 * h, kw);
	}
	if (infrarot > 0.5 && ((CAMERA_VISIBLE_LAYERS & 768u) == 512u || (CAMERA_VISIBLE_LAYERS & 768u) == 256u)) {
		float l = dot(base, vec3(0.2126, 0.7152, 0.0722));
		base = vec3(ir_ziel * (0.86 + 0.28 * l / (l + 0.12)));
		if (OUTPUT_IS_SRGB) {                                    // opengl3 rechnet direkt in sRGB
			base = pow(base, vec3(1.0 / 2.2));
		}
	}
	ALBEDO = base;
	ROUGHNESS = mix(0.82, 0.95, ww);
	SPECULAR = mix(0.32, 0.12, ww);
	if (k > 0.001 || kw > 0.01) {
		vec3 sx = dFdx(VERTEX);
		vec3 sy = dFdy(VERTEX);
		vec3 r1 = cross(sy, NORMAL);
		vec3 r2 = cross(NORMAL, sx);
		float det = dot(sx, r1);
		vec3 grad = sign(det) * (dFdx(hoehe) * r1 + dFdy(hoehe) * r2);
		NORMAL = normalize(abs(det) * NORMAL - grad);
	}
	RIM = rand;
	RIM_TINT = 0.55;
}
