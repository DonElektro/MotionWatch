// Tiefer Schnee nur im Fenster (Nr. haeuser-3, Punkt 2; scripts/schnee.gd): eine Fläche über dem Boden rund um die Figur.
// karte: Punkte alle 0,5 m, umlaufend (Welt-Zelle mod Anzahl): r = Boden (relativ zu y0), g = Anteil der offenen Tiefe,
// b = zusätzliche Verwehung in m (auch negativ: Mulde am Stamm), a = Schatten am Fuss der Dinge. Gelesen mit texelFetch und
// selbst gemittelt: Pi und Handy lesen genaue Zahlenbilder nicht weich. Alles, was sich über mehr als 0,5 m ändert, wird je
// Netzpunkt gerechnet, je Bildpunkt nur Körnung, Windrippeln, Spuren und Glitzern.
// spur: umlaufend: r = eingedrückt, g = Rand, b = Schneefall-Uhr beim Abdruck (mit ihr füllen sich die Spuren wieder).
// schnee.gd setzt für die leichte Fassung «#define LEICHT» davor: ohne Glitzern und ohne Rand an den Spuren.
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D karte : filter_nearest, repeat_disable;
uniform sampler2D spur : filter_linear, repeat_enable;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform int kart_n = 128;                    // Punkte je Seite (Zweierpotenz)
uniform vec2 mitte = vec2(0.0);              // Mitte der geladenen Karte (Welt x / z)
uniform float y0 = 0.0;
uniform float weit = 30.0;                   // m: hier läuft der Schnee auf 0 aus
uniform float auslauf = 8.0;
uniform float verweh = 1.0;
uniform float hoechst = 0.45;
uniform vec4 kopf = vec4(0.0, 0.0, 1.5, 2.6);// MoveEye: x, z, innen frei, ab hier voll
uniform vec2 innen = vec2(0.0);              // Mitte des feinen Netzes
uniform float innen_halb = 0.0;
uniform bool fein = false;
uniform vec2 spur_mitte = vec2(0.0);
uniform float spur_halb = 12.8;
uniform bool spuren = false;                 // gibt es überhaupt Abdrücke?
uniform int spur_n = 512;
uniform float fuell = 0.0;                   // Schneefall-Uhr jetzt (0 … 256, 100 = eine Spur ist voll)
uniform vec3 auge = vec3(0.0, 100.0, 0.0);
uniform vec2 wind_dir = vec2(0.94, 0.34);
uniform float fegen = 0.0;                   // Schneefegen 0 … 1
uniform float fegen_weg = 0.0;               // aufsummierter Weg in m
uniform vec3 sonne = vec3(0.0, 1.0, 0.0);     // zur Sonne
uniform vec3 ton = vec3(0.9, 0.91, 0.93);     // Helligkeit der offenen Fläche gegenüber dem weissen Boden
uniform float form = 1.0;                    // wie stark Buckel im Sonnenlicht hervortreten (0 = Sonne weg)
uniform int hohl_n = 0;                      // Häuser: innen kein Schnee (Mitte, halbe Grösse; cos, sin)
uniform vec4 hohl_a[16];
uniform vec4 hohl_b[16];
uniform vec4 schnee_farbe : source_color = vec4(0.93, 0.94, 0.96, 1.0);

const float ZELLE = 0.5;
varying vec3 welt;
varying vec4 v_g;                            // Steigung: Boden und Buckel (xy), Tiefe (zw)
varying vec4 v_t;                            // Tiefe ohne Spuren, Schatten, Stärke des Rands k, Rippeln
varying vec2 v_r;                            // Steigung der Phase der Rippeln
varying vec4 v_s;                            // satt, Deckkraft Wulst, Mulde in der Spur, Ferne der Rippeln
varying vec2 v_n;                            // nahe an einem Haus (> 0), Versatz der Schleier

vec4 punkt(ivec2 c) {
	return texelFetch(karte, ivec2(c.x & (kart_n - 1), c.y & (kart_n - 1)), 0);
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

float rauschen(vec2 uv) {
	return textureLod(noise_tex, uv, 0.0).r;
}

float wellen(vec2 w) {                       // weiche, breite Buckel ohne Richtung, in m
	return rauschen(w * 0.021) * 0.3 + rauschen(w * 0.075 + 0.37) * 0.05;
}

float mit_spur(float d, vec2 s) {
	return mix(d, min(d * 0.45, 0.025), s.r) + s.g * 0.045 * smoothstep(0.03, 0.12, d);
}

vec2 spur_rand(vec2 w) {                     // x = noch in der Spurkarte
	vec2 a = abs(w - spur_mitte);
	return vec2(1.0 - smoothstep(spur_halb - 1.2, spur_halb - 0.4, max(a.x, a.y)), 0.0);
}

float frisch(vec2 u) {                       // 1 = neuer Abdruck, 0 = zugeschneit
	ivec2 c = ivec2(floor(u * float(spur_n)));
	float b = texelFetch(spur, ivec2(c.x & (spur_n - 1), c.y & (spur_n - 1)), 0).b * 255.0;
	return clamp(1.0 - mod(fuell - b + 256.5, 256.0) / 100.0, 0.0, 1.0);
}

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 v;
	vec4 dx;
	vec4 dz;
	feld(w.xz, v, dx, dz);
	float frei = smoothstep(kopf.z, kopf.w, length(w.xz - kopf.xy));
	float steil = 1.0 - smoothstep(0.6, 0.85, length(vec2(dx.r, dz.r)));       // an der Felswand hält nichts (schnee.gd STEIL_A, STEIL_B)
	float k = (1.0 - smoothstep(weit - auslauf, weit, length(w.xz - mitte))) * steil * frei;
	float roh = schnee_lage.y * v.g + verweh * v.b;
	float d0 = clamp(roh, 0.0, hoechst) * k;
	float ruhig = smoothstep(0.03, 0.1, d0);
	float dist = length(w - auge);
	float h0 = wellen(w.xz);
	vec2 buckel = vec2(wellen(w.xz + vec2(0.5, 0.0)) - h0, wellen(w.xz + vec2(0.0, 0.5)) - h0) / 0.5 * (1.0 - smoothstep(18.0, 32.0, dist)) * ruhig;
	v_g = vec4(vec2(dx.r, dz.r) + buckel, (schnee_lage.y * vec2(dx.g, dz.g) + verweh * vec2(dx.b, dz.b)) * k * step(roh, hoechst) * step(0.0, roh));
	float bieg = rauschen(w.xz * 0.11 + 0.13);
	v_r = wind_dir * 21.0 + vec2(rauschen((w.xz + vec2(0.3, 0.0)) * 0.11 + 0.13) - bieg, rauschen((w.xz + vec2(0.0, 0.3)) * 0.11 + 0.13) - bieg) / 0.3 * 16.0;
	v_t = vec4(d0, clamp(v.a, 0.0, 1.0) * 0.55 * k * frei + (0.45 - rauschen(w.xz * 0.021)) * 0.5, k,
			smoothstep(0.42, 0.62, rauschen(w.xz * 0.045 + 0.61)) * ruhig);
	v_n = vec2(0.0);
	for (int i = 0; i < hohl_n; i++) {        // grosszügig: Eckpunkte bis 1 m neben dem Haus prüfen je Bildpunkt genau
		vec2 r = w.xz - hohl_a[i].xy;
		v_n.x = max(v_n.x, 1.0 - step(length(hohl_a[i].zw) + 1.0, length(r)));
	}
	if (fegen > 0.0) {
		v_n.y = (rauschen(w.xz * 0.03 + fegen_weg * 0.004) - 0.5) * 5.0;          // schlängeln, keine geraden Strahlen
	}
	v_s = vec4(k * smoothstep(0.02, 0.09, d0), 0.045 * smoothstep(0.03, 0.12, d0), smoothstep(0.03, 0.3, d0), (1.0 - smoothstep(5.0, 14.0, dist)) * 0.0045 * v_t.w);
	float d = d0;
	if (fein && spuren) {
		vec2 a = abs(w.xz - innen);
		vec2 u = w.xz / (spur_halb * 2.0);
		float h = 0.8 / float(spur_n);
		vec2 s = (textureLod(spur, u + vec2(h, h), 0.0).rg + textureLod(spur, u + vec2(-h, h), 0.0).rg + textureLod(spur, u + vec2(h, -h), 0.0).rg + textureLod(spur, u + vec2(-h, -h), 0.0).rg) * 0.25;
		s *= frisch(u) * spur_rand(w.xz).x * (1.0 - smoothstep(innen_halb - 0.8, innen_halb - 0.2, max(a.x, a.y)));
		d = mit_spur(d0, s);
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

float zufall(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

void fragment() {
	vec2 w = welt.xz;
	if (!fein) {
		vec2 a = abs(w - innen);
		if (max(a.x, a.y) < innen_halb - 0.3) {
			discard;
		}
	}
	for (int i = 0; i < hohl_n && v_n.x > 0.0; i++) {
		vec2 r = w - hohl_a[i].xy;
		vec2 q = vec2(r.x * hohl_b[i].x - r.y * hohl_b[i].y, r.x * hohl_b[i].y + r.y * hohl_b[i].x);
		if (abs(q.x) < hohl_a[i].z && abs(q.y) < hohl_a[i].w) {
			discard;
		}
	}
	float d0 = v_t.x;
	float korn = texture(noise_tex, w * 0.9).r;
	float dist = length(VERTEX);
	vec2 s = vec2(0.0);
	vec2 gs = vec2(0.0);                                       // Steigung aus den Spuren
	float in_spur = spuren ? spur_rand(w).x : 0.0;
	if (in_spur > 0.0 && dist < 20.0) {
		vec2 u = w / (spur_halb * 2.0);
		float t = 1.05 / float(spur_n);
		vec2 a = textureLod(spur, u + vec2(-t, -t), 0.0).rg;
		vec2 b = textureLod(spur, u + vec2(t, -t), 0.0).rg;
		vec2 c = textureLod(spur, u + vec2(-t, t), 0.0).rg;
		vec2 e = textureLod(spur, u + vec2(t, t), 0.0).rg;
		s = (a + b + c + e) * 0.25;
		if (s.r + s.g > 0.004) {
			// weich gelesen über vier Stellen des 5-cm-Rasters: runde Kanten statt Zacken (nur wo ein Abdruck ist)
			float h = 0.5 / float(spur_n);
			vec2 p0 = textureLod(spur, u + vec2(-h, -h), 0.0).rg;
			vec2 p1 = textureLod(spur, u + vec2(h, -h), 0.0).rg;
			vec2 p2 = textureLod(spur, u + vec2(-h, h), 0.0).rg;
			vec2 p3 = textureLod(spur, u + vec2(h, h), 0.0).rg;
			s = (p0 + p1 + p2 + p3) * 0.25;
			vec2 sx = p1 + p3 - p0 - p2 + textureLod(spur, u + vec2(3.0 * h, -h), 0.0).rg + textureLod(spur, u + vec2(3.0 * h, h), 0.0).rg
					- textureLod(spur, u + vec2(-3.0 * h, -h), 0.0).rg - textureLod(spur, u + vec2(-3.0 * h, h), 0.0).rg;
			vec2 sz = p2 + p3 - p0 - p1 + textureLod(spur, u + vec2(-h, 3.0 * h), 0.0).rg + textureLod(spur, u + vec2(h, 3.0 * h), 0.0).rg
					- textureLod(spur, u + vec2(-h, -3.0 * h), 0.0).rg - textureLod(spur, u + vec2(h, -3.0 * h), 0.0).rg;
			float fr = frisch(u) * in_spur;
			s *= fr;
			fr *= float(spur_n) / (spur_halb * 2.0) / 8.0;
			sx *= fr;
			sz *= fr;
			float senk = d0 - min(d0 * 0.45, 0.025);
			float wulst = v_s.y;
			gs = (vec2(sx.g, sz.g) * wulst - vec2(sx.r, sz.r) * senk) * (1.0 - smoothstep(12.0, 20.0, dist));
		}
	}
	float d = mix(d0, min(d0 * 0.45, 0.025), s.r) + s.g * v_s.y;
	if (d < 0.006 + 0.02 * korn * (1.0 - s.r)) {              // ausgefranster Rand; dahinter der weisse Boden von heute
		discard;
	}
	vec2 g = v_g.xy + v_g.zw * (1.0 - s.r) + gs;
	float p = dot(w, wind_dir) * 21.0 + texture(noise_tex, w * 0.11 + 0.13).r * 16.0;                                          // Windrippeln quer zum Wind, mit Lücken
	if (v_s.w > 0.0) {
		g += (cos(p) + 0.6 * cos(p * 2.0 + 0.9)) * v_s.w * v_r * (1.0 - 0.8 * s.r);
	}
	vec3 n = normalize(vec3(-g.x, 1.0, -g.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// Schatten in Mulden, am Fuss der Dinge und in den Spuren: bläulich, nicht grau
	float loch = s.r * v_s.z;
	float ao = clamp(v_t.y + loch * 0.6, 0.0, 0.85);
	vec3 c = schnee_farbe.rgb * (0.93 + 0.07 * korn);
	// offene Fläche etwas unter dem Weiss des Bodens, damit Buckel und Schatten sichtbar bleiben; zum Rand hin gleich wie er
	float satt = v_s.x;
	float zur = dot(n, sonne) - sonne.y;
	c *= mix(vec3(1.0), ton * clamp(1.0 + zur * 1.3 * form, 0.55, 1.2), satt);
	c *= mix(vec3(1.0), vec3(0.84, 0.93, 1.06), satt * smoothstep(0.02, 0.3, -zur));      // von der Sonne weg: bläulich
	c *= mix(vec3(1.0), vec3(0.5, 0.58, 0.72), ao);
	if (fegen > 0.0) {                                        // Schneefegen: Schleier ziehen mit dem Wind über die Fläche
		vec2 l = vec2(dot(w, wind_dir) - fegen_weg, dot(w, vec2(-wind_dir.y, wind_dir.x)));
		l.y += v_n.y;
		float zug = texture(noise_tex, l * vec2(0.05, 0.16)).r * 0.55 + texture(noise_tex, (l + vec2(-fegen_weg * 0.35, 0.0)) * vec2(0.16, 0.42) + 0.3).r * 0.45;
		c *= 1.0 + (smoothstep(0.42, 0.68, zug) - 0.35) * 0.13 * fegen * satt * (1.0 - smoothstep(18.0, 30.0, dist));
	}
	ALBEDO = c;
	ROUGHNESS = 0.92;
	SPECULAR = 0.25;
#ifndef LEICHT
	if (schnee_lage.z > 0.0 && dist < 12.0 && satt > 0.5) {
		// Glitzern: einzelne Kristalle, gross wie ein Bildpunkt, spiegeln die Sonne. Über Normale und Glanz gerechnet, darum blitzt im
		// Schatten nichts. Welche blitzen, wechselt mit dem Blickwinkel
		float z = 0.011 * exp2(floor(log2(max(dist, 1.5) / 1.5)));
		vec2 zelle = floor(w / z);
		vec3 h = normalize(sonne + (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
		float r = fract(zufall(zelle) + dot(h, vec3(5.3, 2.1, 4.7)));
		vec2 m = fract(w / z) - 0.5;
		if (r < 0.0045 * schnee_lage.z * (1.0 - dist / 12.0) && dot(m, m) < 0.2 && n.y > 0.5) {
			NORMAL = normalize((VIEW_MATRIX * vec4(h, 0.0)).xyz);
			ROUGHNESS = 0.22;
			SPECULAR = 1.0;
			AO = 0.5;                             // nur die Sonne, nicht der helle Himmel
		}
	}
#endif
}
