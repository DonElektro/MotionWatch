// Häuser (Nr. haeuser-1): eine Oberfläche für alle Bauteile eines Gebäudes, damit ein Haus EIN Zeichenaufruf bleibt.
// UV = Meter auf der Fläche (u waagrecht oder längs der Faser, v hoch), UV2.x = Art, UV2.y = Zufallszahl des Teils, COLOR = Farbe.
// Arten: 0 glatt, 1 Bretter, 2 Bruchstein, 3 Putz, 4 Ziegel, 5 Fenster (COLOR = Breite / 4, Höhe / 4, Licht), 6 Balken, 7 Schnee,
// 8 Blech, 9 Laub und Blumen, 10 Kies, 11 Fliesen. Muster werden in der Ferne von selbst glatt (kein Flimmern).
shader_type spatial;
render_mode cull_disabled;

uniform float nacht = 0.0;
uniform float schnee = 0.0;
uniform float nass = 0.0;
// EINFACH (setzt haeuser_netz.gd einfach()): leichte Fassung für Pi, Handy und Browser, ohne Relief, mit billigen Mustern
varying float art;
varying float zahl;
varying vec3 weltn;

float zuf(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
#ifndef EINFACH
float rau(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(zuf(i), zuf(i + vec2(1.0, 0.0)), f.x), mix(zuf(i + vec2(0.0, 1.0)), zuf(i + vec2(1.0, 1.0)), f.x), f.y);
}
vec3 stein(vec2 p) {                          // Abstand zur Fuge, Zahl des Steins
	vec2 g = floor(p);
	vec2 f = fract(p);
	float d1 = 9.0;
	float d2 = 9.0;
	float id = 0.0;
	for (int y = -1; y <= 1; y++) {
		for (int x = -1; x <= 1; x++) {
			vec2 c = vec2(float(x), float(y));
			vec2 o = c + 0.5 + 0.36 * (vec2(zuf(g + c), zuf(g + c + 17.3)) * 2.0 - 1.0) - f;
			float d = max(abs(o.x), abs(o.y)) * 0.6 + length(o) * 0.4;
			if (d < d1) { d2 = d1; d1 = d; id = zuf(g + c + 5.1); } else if (d < d2) { d2 = d; }
		}
	}
	return vec3(d2 - d1, id, d1);
}
float hoehe(int a, vec2 p, float s) {
	if (a == 1) {
		float f = fract(p.y / 0.17);
		return smoothstep(0.0, 0.09, f) * (0.75 + 0.25 * f) + 0.10 * rau(vec2(p.x * 3.0, p.y * 60.0));
	}
	if (a == 2) {
		vec3 q = stein(p * vec2(2.3, 3.7) + s * 31.0);
		return smoothstep(0.03, 0.22, q.x) * (0.7 + 0.3 * q.y) + 0.22 * rau(p * 19.0);
	}
	if (a == 3) { return 0.30 * rau(p * 34.0) + 0.25 * rau(p * 9.0); }
	if (a == 4) {
		float r = p.y / 0.34;
		float w = 0.5 + 0.5 * cos(6.28318 * p.x / 0.24);
		return (1.0 - fract(r)) * 0.8 * smoothstep(0.0, 0.08, fract(r)) + 0.75 * w * w;
	}
	if (a == 6) { return 0.25 * rau(vec2(p.x * 2.5, p.y * 48.0)); }
	if (a == 7) { return 0.5 * rau(p * 5.0); }
	if (a == 8) { return smoothstep(0.03, 0.0, abs(fract(p.x / 0.5) - 0.5) * 0.5); }
	if (a == 9) { return rau(p * 40.0); }
	if (a == 10) { return stein(p * 14.0).x; }
	if (a == 11) { vec2 f = abs(fract(p / 0.4) - 0.5); return smoothstep(0.495, 0.48, max(f.x, f.y)); }
	return 0.0;
}
#endif

void vertex() {
	art = UV2.x;
	zahl = UV2.y;
	weltn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	bool drin = art > 50.0;                       // Innenraum: kein Schnee, keine Nässe
	int a = int(art + 0.5) - (drin ? 100 : 0);
	vec2 p = UV;
	float s = zahl;
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	float r = 0.85;
	float spez = 0.35;
	float met = 0.0;
	vec3 em = vec3(0.0);
	float px = max(length(dFdx(p)), length(dFdy(p)));
	float nah = 1.0 - smoothstep(0.03, 0.11, px);            // wie gut sind die Muster noch zu sehen
#ifdef EINFACH
	if (a == 1) {
		float z = floor(p.y / 0.17);
		vec3 fein = c * (1.06 + 0.36 * zuf(vec2(z, floor(p.x / 2.9 + z * 0.37) + s * 13.0)));
		fein *= mix(0.40, 1.0, smoothstep(0.0, 0.09, fract(p.y / 0.17)));
		c = mix(c * 1.18, fein, nah);
		r = 0.8;
	} else if (a == 2) {                                     // versetzte Steine statt unregelmässiger
		vec2 q = p * vec2(1.9, 3.7);
		float z = floor(q.y);
		q.x += z * 0.37 + s * 5.0;
		vec2 f = abs(fract(q) - 0.5);
		vec3 fein = c * (0.72 + 0.50 * zuf(vec2(floor(q.x), z)));
		fein = mix(fein, c * 0.52, smoothstep(0.42, 0.48, max(f.x + 0.02, f.y)));
		c = mix(c * 0.93, fein, nah);
		r = 0.95;
	} else if (a == 3) {
		c *= 0.975;
		r = 0.95;
	} else if (a == 4) {
		vec2 z = vec2(floor(p.x / 0.24 + 0.5), floor(p.y / 0.34));
		vec3 fein = c * (1.30 + 0.70 * zuf(z + s * 3.0));
		fein *= mix(0.30, 1.0, smoothstep(0.0, 0.16, fract(p.y / 0.34)));
		fein *= 0.62 + 0.38 * smoothstep(0.0, 0.35, 1.0 - 2.0 * abs(fract(p.x / 0.24 + 0.5) - 0.5));
		c = mix(c * 1.25, fein, nah);
		r = 0.78;
	} else if (a == 5) {
		vec2 q = p / max(COLOR.rg * 4.0, vec2(0.01));
		float vor = step(min(q.x, 1.0 - q.x), 0.25);
		vec3 stoff = mix(vec3(0.62, 0.58, 0.50), vec3(0.55, 0.36, 0.28), step(0.6, fract(s * 7.3))) * 0.75;
		c = mix(vec3(0.044, 0.041, 0.039), stoff * 0.42, vor);
		float an = step(1.0 - COLOR.b, fract(s * 13.7 + 0.11));
		em = (mix(vec3(1.0, 0.62, 0.28) * (0.55 + 0.6 * q.y), stoff * vec3(1.0, 0.60, 0.30) * 0.9, vor)) * an * nacht * 1.5;
		r = 0.06;
		spez = 0.75;
	} else if (a == 6) {
		c *= 1.15;
		r = 0.8;
	} else if (a == 7) {
		c = vec3(0.84, 0.88, 0.94);
		r = 0.9;
	} else if (a == 8) {
		r = 0.42;
		met = 0.45;
		spez = 0.5;
	} else if (a == 9) {
		c *= 0.68 + 0.6 * zuf(floor(p * 18.0) + s * 9.0);
		r = 0.9;
	} else if (a == 10) {
		c *= mix(0.95, 0.70 + 0.5 * zuf(floor(p * 14.0)), nah);
		r = 0.95;
	} else if (a == 11) {
		vec2 f = abs(fract(p / 0.4) - 0.5);
		c *= mix(1.0, (0.9 + 0.16 * zuf(floor(p / 0.4) + s)) * mix(1.0, 0.62, smoothstep(0.48, 0.495, max(f.x, f.y))), nah);
		r = 0.6;
	}
#else
	float tief = 0.0;
	if (a == 1) {
		float z = floor(p.y / 0.17);
		float h = hoehe(1, p, s);
		float lang = floor(p.x / 2.9 + zuf(vec2(z, s)) * 3.0);
		float ton = zuf(vec2(z, lang + s * 13.0));
		float ast = smoothstep(0.82, 0.95, rau(vec2(p.x * 2.2, p.y * 9.0) + s * 7.0));
		vec3 fein = c * (1.12 + 0.50 * ton) * (0.86 + 0.22 * rau(vec2(p.x * 1.6, p.y * 55.0 + ton * 30.0)));
		fein *= 1.0 - 0.32 * ast;
		fein *= mix(0.28, 1.0, smoothstep(0.0, 0.07, fract(p.y / 0.17)));
		c = mix(c * 1.18, fein, nah);
		tief = 0.9;
		r = 0.8;
	} else if (a == 2) {
		vec3 q = stein(p * vec2(2.3, 3.7) + s * 31.0);
		vec3 ton = mix(vec3(0.80, 0.78, 0.75), vec3(1.16, 1.08, 0.96), q.y) * (0.72 + 0.5 * fract(q.y * 7.7));
		vec3 fein = c * ton * (0.82 + 0.3 * rau(p * 23.0));
		fein = mix(c * 0.52, fein, smoothstep(0.02, 0.13, q.x));
		c = mix(c * 0.93, fein, nah);
		tief = 1.6;
		r = 0.95;
	} else if (a == 3) {
		c *= 0.93 + 0.09 * rau(p * 0.7 + s * 5.0) + 0.05 * (rau(p * 30.0) - 0.5) * nah;
		tief = 0.22;
		r = 0.95;
	} else if (a == 4) {
		vec2 z = vec2(floor(p.x / 0.24 + 0.5), floor(p.y / 0.34));
		float ton = zuf(z + s * 3.0);
		vec3 fein = c * (1.35 + 0.75 * ton);
		fein = mix(fein, fein * vec3(1.18, 0.92, 0.78), step(0.8, zuf(z + 9.0)));
		fein *= mix(0.30, 1.0, smoothstep(0.0, 0.16, fract(p.y / 0.34)));
		fein *= 0.62 + 0.38 * smoothstep(0.0, 0.35, 0.5 + 0.5 * cos(6.28318 * p.x / 0.24));
		c = mix(c * 1.25, fein, nah);
		c = mix(c, vec3(0.16, 0.17, 0.11), 0.30 * smoothstep(0.55, 0.85, rau(p * 0.8 + s * 11.0)));   // Moos
		tief = 1.3;
		r = 0.78;
	} else if (a == 5) {
		vec2 g = COLOR.rg * 4.0;                              // Scheibe in Metern, UV von der Ecke unten links
		vec2 q = p / max(g, vec2(0.01));
		float falte = 0.75 + 0.25 * sin(p.x * 70.0 + 2.0 * sin(q.y * 3.0));
		float rand = 0.24 + 0.05 * sin(q.y * 4.0 + s * 9.0);
		float vor = 1.0 - smoothstep(rand, rand + 0.02, min(q.x, 1.0 - q.x));
		vec3 raum = mix(vec3(0.028, 0.030, 0.034), vec3(0.060, 0.052, 0.044), q.y);
		vec3 stoff = mix(vec3(0.62, 0.58, 0.50), vec3(0.55, 0.36, 0.28), step(0.6, fract(s * 7.3))) * falte;
		c = mix(raum, stoff * 0.42, vor);
		float an = step(1.0 - COLOR.b, fract(s * 13.7 + 0.11));
		em = (mix(vec3(1.0, 0.62, 0.28) * (0.55 + 0.6 * q.y), stoff * vec3(1.0, 0.60, 0.30) * 0.9, vor)) * an * nacht * 1.5;
		r = 0.06;
		spez = 0.75;
	} else if (a == 6) {
		c *= mix(1.15, 0.92 + 0.46 * rau(vec2(p.x * 1.8, p.y * 46.0) + s * 20.0), nah);
		tief = 0.5;
		r = 0.8;
	} else if (a == 7) {
		c = vec3(0.86, 0.90, 0.96) * (0.95 + 0.06 * rau(p * 1.3));
		tief = 0.3;
		r = 0.9;
	} else if (a == 8) {
		r = 0.42;
		met = 0.45;
		spez = 0.5;
		tief = 0.6;
	} else if (a == 9) {
		c *= 0.62 + 0.7 * rau(p * 30.0 + s * 9.0);
		tief = 0.8;
		r = 0.9;
	} else if (a == 10) {
		c *= mix(0.95, 0.65 + 0.55 * stein(p * 14.0).y, nah);
		tief = 0.8;
		r = 0.95;
	} else if (a == 11) {
		vec2 z = floor(p / 0.4);
		c *= mix(1.0, (0.9 + 0.16 * zuf(z + s)) * mix(0.62, 1.0, hoehe(11, p, s)), nah);
		r = 0.6;
	}
	if (tief > 0.0 && nah > 0.02) {
		float e = 0.006 + px * 0.5;
		float h0 = hoehe(a, p, s);
		vec2 dh = vec2(hoehe(a, p + vec2(e, 0.0), s) - h0, hoehe(a, p + vec2(0.0, e), s) - h0) / e * 0.010 * tief * nah;
		vec3 n = normalize(NORMAL);
		vec3 d1 = dFdx(VERTEX);
		vec3 d2 = dFdy(VERTEX);
		vec2 t1 = dFdx(p);
		vec2 t2 = dFdy(p);
		vec3 q2 = cross(d2, n);
		vec3 q1 = cross(n, d1);
		float det = dot(d1, q2);
		vec3 tu = (q2 * t1.x + q1 * t2.x) / (abs(det) + 1e-9) * sign(det);
		vec3 tv = (q2 * t1.y + q1 * t2.y) / (abs(det) + 1e-9) * sign(det);
		vec3 g = tu * dh.x + tv * dh.y;
		g *= min(1.0, 1.2 / max(length(g), 1e-4));
		NORMAL = normalize(n - g);
	}
#endif
	float deck = schnee * smoothstep(0.45, 0.75, weltn.y);
	c = mix(c, vec3(0.86, 0.90, 0.96), (a == 5 || drin) ? 0.0 : deck);
	float feucht = drin ? 0.0 : nass;
	c *= 1.0 - 0.25 * feucht;
	ALBEDO = c;
	ROUGHNESS = mix(r, r * 0.5, feucht);
	METALLIC = met;
	SPECULAR = spez;
	EMISSION = em;
}
