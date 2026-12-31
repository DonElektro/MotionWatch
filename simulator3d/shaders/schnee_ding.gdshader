// Schnee auf festen Dingen (scripts/schnee_dinge.gd, Nr. haeuser-3, Punkt 2): zweite Schicht (material_overlay) auf Autos, Zäunen,
// Wohnwagen, Tischen. Sie liegt nur auf Flächen, die nach oben zeigen, 1,5 cm dick, in Klumpen, mit ausgefranstem Rand.
// Nur im Fenster: für die Kameras von MoveEye und das Wärmebild fällt das Netz auf einen Punkt zusammen. Durchsichtig gezeichnet,
// darum wirft die Schicht in keinem Bild einen Schatten.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;
#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float dicke = 0.015;             // m
uniform float kiste = -1.0;              // Quader (BoxMesh): halbe Höhe in m, dann hängt der Schnee ausgefranst über die Kante; -1 = andere Netze
uniform float haube = 0.0;               // 1 = eigenes Netz oben auf einer Hecke: deckt mehr, nur unten ausgefranst
uniform int raeume = 0;                  // Innenräume in der Nähe (Kasten im Raum des Hauses): dort liegt kein Schnee
uniform mat4 raum_inv[6];
uniform vec3 raum_min[6];
uniform vec3 raum_max[6];

varying vec3 wpos;
varying float v_deck;
varying float v_oben;
varying float v_tief;                     // Quader: m unter der Oberkante

void vertex() {
	v_deck = schnee_deckung(CAMERA_VISIBLE_LAYERS);
	vec3 wn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	v_oben = wn.y;
	vec4 w = MODEL_MATRIX * vec4(VERTEX, 1.0);
	wpos = w.xyz;
	if (v_deck <= 0.0) {
		VERTEX = vec3(0.0);
	} else {
		vec3 dazu = vec3(0.0, dicke * max(0.4, smoothstep(0.2, 0.6, wn.y)), 0.0);
		if (kiste > 0.0) {                 // Deckel mit Überhang: oben rundum 1 cm breiter, die Seiten rücken mit
			dazu = mat3(MODEL_MATRIX) * vec3(sign(VERTEX.x), 0.0, sign(VERTEX.z));
			dazu = normalize(dazu + vec3(1e-5)) * 0.012 + vec3(0.0, VERTEX.y > 0.0 ? dicke : 0.0, 0.0);
			v_tief = kiste + dicke - VERTEX.y * length(MODEL_MATRIX[1].xyz) - (VERTEX.y > 0.0 ? dicke : 0.0);
		}
		VERTEX = (inverse(MODEL_MATRIX) * (w + vec4(dazu, 0.0))).xyz;
	}
}

void fragment() {
	// die Normalen gestreckter Dächer (bib_objekte.gd «p») stimmen nicht: weicht die Fläche selbst stark ab, gilt sie
	float oben = v_oben;
	vec3 geo = cross(dFdy(VERTEX), dFdx(VERTEX));
	if (dot(geo, geo) > 1e-20) {
		geo = normalize(geo);
		geo *= dot(geo, VERTEX) > 0.0 ? -1.0 : 1.0;
		if (dot(geo, NORMAL) < 0.75) {
			NORMAL = geo;
			oben = (INV_VIEW_MATRIX * vec4(geo, 0.0)).y;
		}
	}
	if (v_deck <= 0.0 || (oben < 0.3 && (kiste < 0.0 || oben < -0.1))) {
		discard;
	}
	for (int i = 0; i < raeume; i++) {
		vec3 q = (raum_inv[i] * vec4(wpos, 1.0)).xyz;
		if (all(greaterThan(q, raum_min[i])) && all(lessThan(q, raum_max[i]))) {
			discard;
		}
	}
	float k1 = texture(noise_tex, wpos.xz * 0.7 + wpos.y * 0.3).r;
	float k2 = texture(noise_tex, wpos.xz * 3.7 - wpos.y * 0.9).r;
	float k = k1 * 0.55 + k2 * 0.45;
	float h = oben + (k - 0.5) * 0.9 - mix(1.45, 0.62 - 0.17 * haube, v_deck);      // > 0: hier liegt Schnee, je mehr, desto dicker
	ALPHA = smoothstep(0.0, 0.07, h);
	if (oben < 0.3) {                    // Seite eines Quaders: nur ein ausgefranster Streifen unter der Oberkante
		float lippe = min(0.05, kiste * 0.7) * v_deck * (0.35 + 2.2 * max(k2 - 0.3, 0.0));
		h = lippe - v_tief;
		ALPHA = smoothstep(0.0, 0.006, h) * smoothstep(0.35, 0.7, v_deck);
		h = 0.15 + h * 3.0;
	}
	if (ALPHA < 0.004) {                 // nichts zu sehen: kein Licht rechnen
		discard;
	}
	ALBEDO = vec3(0.84, 0.87, 0.93) * mix(0.8, 1.02, smoothstep(0.0, 0.3, h)) * (0.95 + 0.1 * k2);
	// Wölbung aus der Dicke (Ableitung im Bild, wie foliage.gdshader)
	vec3 sx = dFdx(VERTEX);
	vec3 sy = dFdy(VERTEX);
	float d = min(h, 0.3) * 0.06 + k2 * 0.01;
	vec3 r1 = cross(sy, NORMAL);
	vec3 r2 = cross(NORMAL, sx);
	float det = dot(sx, r1);
	vec3 grad = sign(det) * (dFdx(d) * r1 + dFdy(d) * r2);
	vec3 nn = abs(det) * NORMAL - grad;
	if (dot(nn, nn) > 1e-20) {
		NORMAL = normalize(nn);
	}
	ROUGHNESS = 0.92;
	SPECULAR = 0.2;
}
