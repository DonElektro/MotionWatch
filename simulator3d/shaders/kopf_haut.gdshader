shader_type spatial;
// Haut der Spielfigur (figur_kopf.gd, Köpfe-Paket): Bild = Röte / Lippen / Bartschatten (linear, 0.6 = Hautfarbe), Alpha = Haaransatz und
// Brauen; hoehe = Poren / Lippenfältchen, Rauheit, Durchscheinen. Licht wandert rötlich über die Schattengrenze (weiche Haut).
// COLOR.rgb = Umgebungsverdeckung, COLOR.a: 1 mit Bild, 0.5 Haut ohne Bild, 0 Farbe steht in COLOR. UV2 = Höhe / Tiefe in Ruhe (m).
render_mode cull_back;
uniform vec3 haut : source_color = vec3(0.85, 0.66, 0.55);
uniform vec3 haarfarbe : source_color = vec3(0.3, 0.2, 0.1);
uniform sampler2D bild : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D hoehe : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 hut = vec3(1.0, 0.0, 9.0);          // Rand der Kopfbedeckung: hut.xy . UV2 = hut.z
uniform float hut_druck = 0.0;
uniform float hut_tief = 0.02;                    // so weit reicht ihr Schatten
uniform float relief = 0.00035;
uniform sampler2D sommer : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_black;
uniform float sommer_kraft = 0.0;                 // Sommersprossen
uniform float stoppeln = 0.0;                     // Bartschatten (hoehe.a = wo der Bart wächst)
uniform vec2 auge = vec2(1.6, 0.1);                // Ort der Augen (y, z)
uniform vec3 kahl = vec3(9.0, 0.0, 0.0);          // Glatze: Höhe (y), Augen (z), 1 = auch hinten
varying float durch;
varying vec3 rand_ao;

void vertex() {
	// unter der Kopfbedeckung den Kopf etwas kleiner: die Haut schaut nie durch den Stoff
	float ue = dot(hut.xy, UV2) - hut.z;
	VERTEX -= NORMAL * smoothstep(-0.001, 0.02, ue) * hut_druck;
}

void fragment() {
	vec4 b = texture(bild, UV);
	vec4 h = texture(hoehe, UV);
	float mit = step(0.75, COLOR.a);
	vec3 ao = pow(clamp(COLOR.rgb, 0.0, 1.0), vec3(0.72, 1.0, 1.08));
	float u = dot(hut.xy, UV2) - hut.z;
	float unter = smoothstep(-hut_tief, 0.004, u);
	vec3 c = mix(haut, haut * b.rgb / 0.6, mit);
	float wo = (1.0 - smoothstep(auge.x - 0.004, auge.x + 0.022, UV2.x)) * smoothstep(auge.x - 0.062, auge.x - 0.030, UV2.x) * smoothstep(auge.y - 0.035, auge.y - 0.005, UV2.y);
	c *= mix(vec3(1.0), vec3(0.66, 0.50, 0.42), texture(sommer, UV).r * sommer_kraft * mit * (0.10 + 0.90 * wo));
	c = mix(c, haarfarbe * 0.75, h.a * stoppeln * mit * 0.55 * smoothstep(0.25, 0.7, h.r + 0.25));
	float ohne = max(smoothstep(-0.006, 0.006, UV2.x - kahl.x), kahl.z * smoothstep(0.03, 0.045, kahl.y - UV2.y));
	c = mix(c, haarfarbe * 0.75, b.a * mit * 0.9 * (1.0 - ohne));
	c *= 1.0 - 0.2 * smoothstep(-0.01, 0.03, UV2.x - kahl.x);      // Glatze: braun gebrannt, blendet nicht
	c *= ao * mix(1.0, 0.45, unter);
	if (COLOR.a < 0.25) c = COLOR.rgb;
	// auch ohne Sonne plastisch: Himmel von oben, Boden dunkler (das Umgebungslicht des Simulators ist rundum gleich)
	vec3 nw = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	c *= mix(0.70, 1.06, smoothstep(-0.9, 0.75, nw.y + 0.25 * dot(NORMAL, vec3(-0.5, 0.3, 0.8))));
	ALBEDO = c;
	ROUGHNESS = mix(0.55, h.g, mit);
	SPECULAR = 0.4;
	durch = mix(0.35, h.b, mit);
	rand_ao = ao;
#ifndef EINFACH
	// Relief aus der Höhe
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX);
	vec3 r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx);
	float det = dot(dx, r1);
	vec2 tx = 1.0 / vec2(textureSize(hoehe, 0));
	vec2 ux = dFdx(UV), uy = dFdy(UV);
	float hx = (texture(hoehe, UV + ux).r - h.r) * relief, hy = (texture(hoehe, UV + uy).r - h.r) * relief;
	vec3 g = sign(det) * (hx * r1 + hy * r2);
	vec3 nn = normalize(abs(det) * NORMAL - g);
	float nah = 1.0 - smoothstep(0.7, 2.5, max(length(ux), length(uy)) / tx.x * 0.8);
	NORMAL = normalize(mix(NORMAL, nn, mit * nah));
#endif
}

void light() {
	float nl = dot(NORMAL, LIGHT);
	vec3 w = vec3(0.17, 0.12, 0.10) * (0.75 + 0.7 * durch);
	vec3 d = clamp((vec3(nl) + w) / ((1.0 + w) * (1.0 + w)), 0.0, 1.0);
	vec3 at = vec3(ATTENUATION);
	at = mix(at, pow(at, vec3(0.95, 1.0, 1.01)), 0.8);
	// Gegenlicht durch Ohren und Nasenflügel
	d += vec3(0.55, 0.10, 0.05) * durch * durch * 0.35 * pow(clamp(dot(VIEW, -normalize(LIGHT + NORMAL * 0.35)), 0.0, 1.0), 3.0);
	DIFFUSE_LIGHT += d * at * LIGHT_COLOR / PI;
	vec3 hv = normalize(VIEW + LIGHT);
	float nh = clamp(dot(NORMAL, hv), 0.0, 1.0);
	float a = ROUGHNESS * ROUGHNESS;
	float a2 = a * a;
	float dd = nh * nh * (a2 - 1.0) + 1.0;
	float sp = a2 / (PI * dd * dd);
	float b2 = a2 * 0.18;
	dd = nh * nh * (b2 - 1.0) + 1.0;
	sp = mix(sp, b2 / (PI * dd * dd), 0.15);
	float fr = 0.028 + 0.5 * pow(1.0 - clamp(dot(VIEW, hv), 0.0, 1.0), 5.0);
	SPECULAR_LIGHT += sp * fr * 0.25 * clamp(nl, 0.0, 1.0) * ATTENUATION * rand_ao * LIGHT_COLOR;
}
