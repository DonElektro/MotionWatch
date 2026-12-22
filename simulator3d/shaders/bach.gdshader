// Bach mit Strömung (grafik_natur.gd, «5 Wasser», 21.12.2026; nicht in Lite): die Wellen wandern bachab (schneller, wo es
// steil ist), Schaum über Stufen und am Ufer, im Flachen der Grund (Steine), in der Mitte tiefer und dunkler grünlich.
// UV = (quer in m, längs in m), UV2 = (-1 linkes Ufer … 1 rechtes Ufer, steil 0 … 1). Winter: Eis und Schnee wie bisher (grau-weiss, matt).
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D wellen : hint_normal, repeat_enable, filter_linear_mipmap;
uniform float winter = 0.0;
uniform float tempo = 1.0;
uniform float spiegel = 0.0;          // wie bergsee.gdshader: Himmel im Spiegel selbst (Normal / OpenGL)
uniform vec3 sky_top : source_color = vec3(0.25, 0.45, 0.8);
uniform vec3 sky_hor : source_color = vec3(0.7, 0.78, 0.88);

varying vec2 rs;

void vertex() {
	rs = UV2;
}

void fragment() {
	vec2 p = UV;
	float mid = 1.0 - abs(rs.x);                           // 0 Ufer … 1 Mitte
	float steil = rs.y;
	// natürliches Ufer: ausgefranster Rand statt gerader Kante (das Band ist dafür etwas breiter)
	float ufer = texture(noise_tex, p * 0.21 + vec2(0.17)).r * 0.34 + texture(noise_tex, p * 0.9).r * 0.12;
	if (mid < ufer - 0.06) {
		discard;
	}
	mid = clamp((mid - ufer + 0.06) * 1.35, 0.0, 1.0);
	if (winter > 0.5) {
		float n = texture(noise_tex, p * 0.3).r;
		ALBEDO = mix(vec3(0.62, 0.67, 0.7), vec3(0.86, 0.9, 0.93), smoothstep(0.3, 0.7, n));
		ROUGHNESS = 0.55;
	} else {
		float v = tempo * (0.9 + 3.2 * steil);             // m/s bachab
		// zwei Phasen (nichts dehnt sich mit der Zeit): jede Welle lebt eine Weile und blendet über
		float ph = fract(TIME * 0.12);
		float ph2 = fract(TIME * 0.12 + 0.5);
		float wa = abs(ph * 2.0 - 1.0);
		vec2 o1 = vec2(0.0, -ph * v * 8.3);
		vec2 o2 = vec2(0.37, -ph2 * v * 8.3 + 0.61);
		vec3 n1 = mix(texture(wellen, (p + o1) * vec2(0.5, 0.28)).rgb, texture(wellen, (p + o2) * vec2(0.5, 0.28)).rgb, wa);
		vec3 n2 = texture(wellen, (p * 1.9 + vec2(0.0, -TIME * v * 1.9)) * vec2(0.55, 0.4) + 0.31).rgb;
		vec3 nm = normalize(mix(n1, n2, 0.4) * 2.0 - 1.0);
		float nk = 0.35 + 0.8 * steil;                       // (Band ohne Tangenten: Normale direkt, liegt flach)
		vec3 nw = normalize(vec3(nm.x * nk, 1.0, nm.y * nk));
		NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nw, 0.0)).xyz);
		// der Grund: Steine, Kies (im Flachen gut zu sehen)
		float st = texture(noise_tex, p * 0.42).r;
		float st2 = texture(noise_tex, p * 1.9 + vec2(0.3)).r;
		vec3 bed = mix(vec3(0.09, 0.085, 0.07), vec3(0.4, 0.38, 0.32), smoothstep(0.4, 0.68, st)) * (0.65 + 0.6 * st2);
		float deep = smoothstep(0.15, 0.95, mid);
		vec3 w = mix(bed * vec3(0.72, 0.86, 0.82), vec3(0.035, 0.062, 0.05), deep * 0.75);
		// Schaum: über Stufen (steil) in Fäden, die mitziehen; etwas am Ufer und um Steine
		// (Fäden: quer fein, längs lang gezogen)
		float f = texture(noise_tex, (p + vec2(0.0, -TIME * v * 1.15)) * vec2(1.6, 0.09)).r;
		float f2 = texture(noise_tex, (p * 1.4 + vec2(0.5, -TIME * v * 1.4)) * vec2(1.1, 0.12)).r;
		float ff = f * 0.6 + f2 * 0.4;
		float foam = smoothstep(0.66 - 0.22 * steil, 0.8 - 0.2 * steil, ff) * smoothstep(0.1, 0.6, steil) * 0.85;
		foam += smoothstep(0.18, 0.0, mid) * smoothstep(0.6, 0.78, f2) * 0.35;             // am Ufer
		foam += smoothstep(0.7, 0.76, st) * smoothstep(0.55, 0.75, f) * 0.35 * (1.0 - deep * 0.6);   // hinter Steinen
		foam = clamp(foam, 0.0, 1.0);
		ALBEDO = mix(w, vec3(0.88, 0.91, 0.93), foam);
		ROUGHNESS = mix(0.03, 0.55, foam);
		SPECULAR = 0.5 * (1.0 - 0.75 * spiegel);
		if (spiegel > 0.001) {
			vec3 vv = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
			vec3 nwW = normalize((MODEL_MATRIX * vec4(nw, 0.0)).xyz);
			float cw = clamp(dot(nwW, vv), 0.0, 1.0);
			float F = (0.03 + 0.97 * pow(1.0 - cw, 5.0)) * (1.0 - foam);
			vec3 rr = reflect(-vv, nwW);
			EMISSION = mix(sky_hor, sky_top, pow(clamp(rr.y, 0.0, 1.0), 0.45)) * F * spiegel * 0.6;
			ALBEDO *= 1.0 - F * spiegel * 0.7;
		}
	}
	METALLIC = 0.0;
}
