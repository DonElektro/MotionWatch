// Tiefer Schnee nur im Fenster (Nr. haeuser-3, Punkt 2; scripts/schnee.gd): eine Fläche über dem Boden rund um die Figur.
// karte: 128 × 128 Punkte alle 0,5 m, umlaufend (Welt-Zelle mod 128): r = Boden (relativ zu y0), g = Anteil der offenen Tiefe,
// b = zusätzliche Verwehung in m (auch negativ: Mulde am Stamm), a = Schatten am Fuss der Dinge. Gelesen mit texelFetch und
// selbst gemittelt: Pi und Handy lesen genaue Zahlenbilder nicht weich.
// spur: 512 × 512 Punkte zu 5 cm, umlaufend: r = eingedrückt, g = Rand.
shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D karte : filter_nearest, repeat_disable;
uniform sampler2D spur : filter_linear, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec2 mitte = vec2(0.0);              // Mitte der geladenen Karte (Welt x / z)
uniform float y0 = 0.0;
uniform float weit = 30.0;                   // m: hier läuft der Schnee auf 0 aus
uniform float verweh = 1.0;
uniform float hoechst = 0.45;
uniform vec2 innen = vec2(0.0);              // Mitte des feinen Netzes
uniform float innen_halb = 5.0;
uniform bool fein = false;
uniform vec2 spur_mitte = vec2(0.0);
uniform vec3 auge = vec3(0.0, 100.0, 0.0);
uniform vec2 wind_dir = vec2(0.94, 0.34);
uniform vec3 sonne = vec3(0.0, 1.0, 0.0);     // zur Sonne
uniform vec3 ton = vec3(0.9, 0.91, 0.93);     // Helligkeit der offenen Fläche gegenüber dem weissen Boden
uniform float form = 1.0;                    // wie stark Buckel im Sonnenlicht hervortreten (0 = Sonne weg)
uniform int hohl_n = 0;                      // Häuser: innen kein Schnee (Mitte, halbe Grösse; cos, sin)
uniform vec4 hohl_a[16];
uniform vec4 hohl_b[16];
uniform vec4 schnee_farbe : source_color = vec4(0.93, 0.94, 0.96, 1.0);

const float ZELLE = 0.5;
const int N = 128;
const float SPUR_M = 25.6;
varying vec3 welt;

vec4 punkt(ivec2 c) {
	return texelFetch(karte, ivec2(c.x & (N - 1), c.y & (N - 1)), 0);
}

float boden(vec2 w) {                        // wie das Gelände: gerade zwischen den Punkten
	vec2 q = w / ZELLE;
	vec2 f = fract(q);
	ivec2 i = ivec2(floor(q));
	return mix(mix(punkt(i).r, punkt(i + ivec2(1, 0)).r, f.x), mix(punkt(i + ivec2(0, 1)).r, punkt(i + ivec2(1, 1)).r, f.x), f.y);
}

void feld(vec2 w, out vec4 v, out vec4 dx, out vec4 dz) {      // weich (quadratischer B-Spline) mit Steigung
	vec2 q = w / ZELLE;
	vec2 m = floor(q + 0.5);
	vec2 f = q - m;
	ivec2 i = ivec2(m);
	vec3 wx = vec3(0.5 * (0.5 - f.x) * (0.5 - f.x), 0.75 - f.x * f.x, 0.5 * (0.5 + f.x) * (0.5 + f.x));
	vec3 wz = vec3(0.5 * (0.5 - f.y) * (0.5 - f.y), 0.75 - f.y * f.y, 0.5 * (0.5 + f.y) * (0.5 + f.y));
	vec3 ax = vec3(f.x - 0.5, -2.0 * f.x, f.x + 0.5) / ZELLE;
	vec3 az = vec3(f.y - 0.5, -2.0 * f.y, f.y + 0.5) / ZELLE;
	v = vec4(0.0);
	dx = vec4(0.0);
	dz = vec4(0.0);
	for (int b = 0; b < 3; b++) {
		vec4 p0 = punkt(i + ivec2(-1, b - 1));
		vec4 p1 = punkt(i + ivec2(0, b - 1));
		vec4 p2 = punkt(i + ivec2(1, b - 1));
		vec4 z = p0 * wx.x + p1 * wx.y + p2 * wx.z;
		v += z * wz[b];
		dx += (p0 * ax.x + p1 * ax.y + p2 * ax.z) * wz[b];
		dz += z * az[b];
	}
}

float rand_k(vec2 w) {
	return 1.0 - smoothstep(weit - 8.0, weit, length(w - mitte));
}

float tief(vec4 v, float k) {
	return clamp(schnee_lage.y * v.g + verweh * v.b, 0.0, hoechst) * k;
}

float steil(vec4 dx, vec4 dz) {              // an der Felswand hält nichts (schnee.gd STEIL_A, STEIL_B)
	return 1.0 - smoothstep(0.6, 0.85, length(vec2(dx.r, dz.r)));
}

vec2 spur_hier(vec2 w) {
	vec2 a = abs(w - spur_mitte);
	vec2 u = w / SPUR_M;
	float h = 0.5 / 512.0;                   // vier Stellen gemittelt: runde Kanten statt Zacken im 5-cm-Raster
	vec2 s = (texture(spur, u + vec2(h, h)).rg + texture(spur, u + vec2(-h, h)).rg + texture(spur, u + vec2(h, -h)).rg + texture(spur, u + vec2(-h, -h)).rg) * 0.25;
	return s * (1.0 - smoothstep(11.6, 12.4, max(a.x, a.y)));
}

float mit_spur(float d, vec2 s) {
	return mix(d, min(d, 0.025), s.r) + s.g * 0.045 * smoothstep(0.03, 0.12, d);
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 v;
	vec4 dx;
	vec4 dz;
	feld(w.xz, v, dx, dz);
	float d = tief(v, rand_k(w.xz) * steil(dx, dz));
	if (fein) {
		vec2 a = abs(w.xz - innen);
		vec2 s = spur_hier(w.xz) * (1.0 - smoothstep(innen_halb - 0.8, innen_halb - 0.2, max(a.x, a.y)));
		d = mit_spur(d, s);
	}
	float y = y0 + boden(w.xz) + d;
	// eine tiefe Kamera taucht nicht unter die Fläche
	float nah = 1.0 - smoothstep(0.35, 1.1, length(w.xz - auge.xz));
	y = mix(y, min(y, auge.y - 0.14), nah);
	w.y = y;
	welt = w;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

float wellen(vec2 w) {                       // weiche, breite Buckel ohne Richtung, in m
	return texture(noise_tex, w * 0.021).r * 0.3 + texture(noise_tex, w * 0.075 + 0.37).r * 0.05;
}

float rippeln(vec2 w) {                      // kleine Windrippeln quer zum Wind, mit Lücken, in m
	float stelle = texture(noise_tex, w * 0.045 + 0.61).r;
	float biegt = texture(noise_tex, w * 0.11 + 0.13).r;
	float p = dot(w, wind_dir) * 21.0 + biegt * 16.0;
	return (sin(p) + 0.3 * sin(p * 2.0 + 0.9)) * 0.0045 * smoothstep(0.42, 0.62, stelle);
}

void fragment() {
	vec2 w = welt.xz;
	if (!fein) {
		vec2 a = abs(w - innen);
		if (max(a.x, a.y) < innen_halb - 0.3) {
			discard;
		}
	}
	for (int i = 0; i < hohl_n; i++) {
		vec2 r = w - hohl_a[i].xy;
		vec2 q = vec2(r.x * hohl_b[i].x - r.y * hohl_b[i].y, r.x * hohl_b[i].y + r.y * hohl_b[i].x);
		if (abs(q.x) < hohl_a[i].z && abs(q.y) < hohl_a[i].w) {
			discard;
		}
	}
	vec4 v;
	vec4 dx;
	vec4 dz;
	feld(w, v, dx, dz);
	float k = rand_k(w) * steil(dx, dz);
	float d0 = tief(v, k);
	vec2 s = spur_hier(w);
	float d = mit_spur(d0, s);
	float korn = texture(noise_tex, w * 0.9).r;
	if (d < 0.006 + 0.02 * korn * (1.0 - s.r)) {              // ausgefranster Rand; dahinter der weisse Boden von heute
		discard;
	}
	float dist = length(VERTEX);
	vec2 g = vec2(dx.r, dz.r) + (schnee_lage.y * vec2(dx.g, dz.g) + verweh * vec2(dx.b, dz.b)) * k * step(d0, hoechst - 0.001);
	float e = 0.05;                                           // Spuren
	if (dist < 16.0) {
		float ax = mit_spur(d0, spur_hier(w + vec2(e, 0.0))) - mit_spur(d0, spur_hier(w - vec2(e, 0.0)));
		float az = mit_spur(d0, spur_hier(w + vec2(0.0, e))) - mit_spur(d0, spur_hier(w - vec2(0.0, e)));
		g += vec2(ax, az) / (2.0 * e) * (1.0 - smoothstep(10.0, 16.0, dist));
	}
	float ruhig = (1.0 - 0.8 * s.r) * smoothstep(0.03, 0.1, d0);
	float we = 0.5;
	float h0 = wellen(w);
	g += vec2(wellen(w + vec2(we, 0.0)) - h0, wellen(w + vec2(0.0, we)) - h0) / we * (1.0 - smoothstep(18.0, 32.0, dist)) * ruhig;
	if (dist < 14.0) {
		float r0 = rippeln(w);
		g += vec2(rippeln(w + vec2(0.03, 0.0)) - r0, rippeln(w + vec2(0.0, 0.03)) - r0) / 0.03 * (1.0 - smoothstep(5.0, 14.0, dist)) * ruhig;
	}
	vec3 n = normalize(vec3(-g.x, 1.0, -g.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// Schatten in Mulden, am Fuss der Dinge und in den Spuren: bläulich, nicht grau
	float loch = s.r * smoothstep(0.03, 0.3, d0);
	float ao = clamp(v.a * 0.55 * k + loch * 0.6 + (0.45 - texture(noise_tex, w * 0.021).r) * 0.5, 0.0, 0.85);
	vec3 c = schnee_farbe.rgb * (0.93 + 0.07 * korn);
	// offene Fläche etwas unter dem Weiss des Bodens, damit Buckel und Schatten sichtbar bleiben; zum Rand hin gleich wie er
	float satt = k * smoothstep(0.02, 0.09, d0);
	float zur = dot(n, sonne) - sonne.y;
	c *= mix(vec3(1.0), ton * clamp(1.0 + zur * 1.3 * form, 0.55, 1.2), satt);
	c *= mix(vec3(1.0), vec3(0.84, 0.93, 1.06), satt * smoothstep(0.02, 0.3, -zur));      // von der Sonne weg: bläulich
	ALBEDO = c * mix(vec3(1.0), vec3(0.5, 0.58, 0.72), ao);
	ROUGHNESS = 0.92;
	SPECULAR = 0.25;
}
