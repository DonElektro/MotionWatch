// «Neuer Himmel» (himmel.gd): rechnet die Wolken EINMAL beim Start als kleine Bilder (kein Foto, keine fremde Datei). Der Himmel
// selbst (himmel.gdshader) liest danach nur noch zwei, drei Mal pro Punkt daraus - darum geht es auch auf dem Pi und im Browser.
// teil 0: Streifen, von der Seite gesehen (3 übereinander: lose Haufenwolken, breite Wolkenbänke, Gewittertürme), waagrecht
//         nahtlos: r = Deckung, g = Licht von oben, b = Licht von links, a = Licht von rechts
// teil 1: Wolkenfeld, von unten gesehen, in beiden Richtungen nahtlos: r = Deckung, g = Licht von oben, b / a = Licht von +x / +z
shader_type canvas_item;
render_mode blend_disabled, unshaded;

uniform int teil = 0;
uniform vec2 groesse = vec2(1024.0, 768.0);

varying vec2 pix;

float h13(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.zyx + 31.32);
	return fract((p.x + p.y) * p.z);
}

vec3 h33(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

// glattes Rauschen, nahtlos nach per Zellen
float vn(vec3 p, vec3 per) {
	vec3 i = floor(p);
	vec3 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	vec3 a = mod(i, per);
	vec3 b = mod(i + 1.0, per);
	return mix(mix(mix(h13(a), h13(vec3(b.x, a.y, a.z)), f.x), mix(h13(vec3(a.x, b.y, a.z)), h13(vec3(b.x, b.y, a.z)), f.x), f.y),
			mix(mix(h13(vec3(a.x, a.y, b.z)), h13(vec3(b.x, a.y, b.z)), f.x), mix(h13(vec3(a.x, b.y, b.z)), h13(b), f.x), f.y), f.z);
}

// runde Ballen (Zellen): 1 = Mitte eines Ballens, 0 = Furche dazwischen
float ballen(vec3 p, vec3 per) {
	vec3 i = floor(p);
	vec3 f = p - i;
	float d = 1.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			for (int z = -1; z <= 1; z++) {
				vec3 o = vec3(float(x), float(y), float(z));
				vec3 r = o + h33(mod(i + o, per)) - f;
				d = min(d, dot(r, r));
			}
		}
	}
	return 1.0 - sqrt(d);
}

// ---- von der Seite: x 0 … 4 (nahtlos), y 0 … 1, z Tiefe: jede Wolke ist ein Haufen aus Kugeln, unten flach abgeschnitten ----
float huelle(vec3 p, int art) {
	float best = -1.0;
	int n = art == 0 ? 7 : (art == 1 ? 6 : 2);
	int m = art == 2 ? 24 : (art == 1 ? 13 : 10);
	for (int k = 0; k < n; k++) {
		vec3 r = h33(vec3(float(k) * 3.0 + 1.0, float(art) * 7.0 + 2.0, 5.0));
		float fk = (float(k) + 0.5 + (r.x - 0.5) * 0.7) / float(n) * 4.0;
		float dx = p.x - fk;
		dx -= 4.0 * floor(dx / 4.0 + 0.5);
		float w = art == 0 ? mix(0.13, 0.34, r.y) : (art == 1 ? mix(0.4, 0.62, r.y) : (k == 0 ? 0.25 : 0.2));
		float h = art == 0 ? w * mix(0.85, 1.3, r.z) + 0.05 : (art == 1 ? mix(0.32, 0.6, r.z) : (k == 0 ? 0.74 : 0.52));
		if (abs(dx) > w * (art == 2 ? 3.2 : 2.0) + 0.1) {
			continue;
		}
		for (int j = 0; j < m; j++) {
			vec3 q = h33(vec3(float(j) * 5.0 + 3.0, float(k) * 11.0 + 7.0, float(art) * 13.0 + 1.0));
			float fj = (float(j) + 0.5) / float(m);
			vec3 c;
			float ra;
			if (art == 2) {
				// Turm: Kugeln übereinander, unten breit, in der Mitte schlank, oben der Amboss
				// (unten breiter Fuss, der im Dunst verschwindet; nach oben schmaler, ohne Taille)
				float v = pow(fj, 1.15);
				c = vec3((fract(float(j) * 0.618 + q.x * 0.25) - 0.5) * w * mix(3.4, 1.7, smoothstep(0.0, 0.8, v)), v * h * 0.93, (q.z - 0.5) * 0.3);
				ra = w * mix(0.78, 0.72, v) * mix(0.8, 1.15, q.y);
			} else {
				float ax = (fj * 2.0 - 1.0) + (q.x - 0.5) * 0.4;
				float mitte = 1.0 - ax * ax * 0.85;
				ra = h * (art == 0 ? mix(0.36, 0.58, q.y) : mix(0.26, 0.5, q.y)) * (0.45 + 0.55 * mitte);
				c = vec3(ax * w, (h - ra) * mitte * mix(0.15, 1.0, q.z), (q.y - 0.5) * 0.7 * w);
			}
			best = max(best, ra - length(vec3(dx, p.y, p.z) - c));
		}
		if (art == 2) {
			// Amboss: läuft nach beiden Seiten dünn aus (mit dem Höhenwind etwas weiter nach rechts)
			float ex = (dx - 0.25 * w) / (w * 2.7);
			float ey = (p.y - h * 0.93) / mix(0.24, 0.05, smoothstep(0.05, 0.85, abs(ex)));
			best = max(best, (1.0 - length(vec3(ex, ey, p.z / 0.5))) * 0.13);
		}
	}
	return best;
}

float dichte_s(vec3 p, int art, bool fein) {
	float y0 = 0.09 + 0.014 * sin(p.x * 3.14159) + 0.008 * sin(p.x * 7.85398 + 1.0);
	vec3 q = vec3(p.x, p.y - y0, p.z);
	if (q.y < -0.03) {
		return 0.0;
	}
	float r = min(huelle(q, art), q.y * 0.9 + 0.03);          // flache, weiche Unterseite
	float amp = mix(0.05, art == 0 ? 0.11 : 0.15, smoothstep(0.0, 0.14, q.y));
	if (r < -0.01) {
		return 0.0;
	}
	float b = ballen(p * 7.0 + vec3(0.0, 3.0, 9.0), vec3(28.0, 64.0, 64.0)) * 0.55;
	if (fein) {
		b += ballen(p * 16.0 + vec3(0.0, 3.0, 20.0), vec3(64.0, 64.0, 64.0)) * 0.27;
		b += vn(p * 36.0 + vec3(0.0, 3.0, 40.0), vec3(144.0, 128.0, 128.0)) * 0.18;
	} else {
		b += 0.2;
	}
	return clamp((r - (0.8 - b) * amp) * (art == 2 ? mix(12.0, 6.0, smoothstep(0.3, 0.55, q.y)) : 15.0), 0.0, 1.0);
}

// ---- von unten: x / z 0 … 1 (nahtlos), y Höhe ----
float dichte_u(vec3 p, bool fein) {
	float m = vn(vec3(p.x * 4.0, 0.5, p.z * 4.0), vec3(4.0, 64.0, 4.0)) * 0.5 + vn(vec3(p.x * 9.0, 3.5, p.z * 9.0), vec3(9.0, 64.0, 9.0)) * 0.3
			+ vn(vec3(p.x * 19.0, 7.5, p.z * 19.0), vec3(19.0, 64.0, 19.0)) * 0.2;
	float r = min((m - 0.36) * 0.62 - p.y, (m - 0.36) * 0.5);
	r = min(r, p.y * 1.2 + 0.02 + 0.04 * m);
	if (r < -0.02) {
		return 0.0;
	}
	float b = ballen(p * 11.0 + vec3(0.0, 5.0, 0.0), vec3(11.0, 64.0, 11.0)) * 0.6;
	if (fein) {
		b += ballen(p * 27.0 + vec3(0.0, 5.0, 0.0), vec3(27.0, 64.0, 27.0)) * 0.26;
		b += vn(p * 80.0 + vec3(0.0, 5.0, 0.0), vec3(80.0, 128.0, 80.0)) * 0.14;
	} else {
		b += 0.18;
	}
	return clamp((r - (0.72 - b) * 0.11) * 30.0, 0.0, 1.0);
}

float dens(vec3 p, int art, bool fein) {
	return art < 3 ? dichte_s(p, art, fein) : dichte_u(p, fein);
}

float licht(vec3 p, vec3 l, int art, float sig) {
	float od = 0.0;
	float st = 0.028;
	float t = 0.012;
	for (int i = 0; i < 5; i++) {
		od += dens(p + l * (t + st * 0.5), art, i < 1) * st;
		t += st;
		st *= 1.65;
	}
	return 0.72 * exp(-od * sig) + 0.28 * exp(-od * sig * 0.22);
}

void vertex() {
	pix = VERTEX;
}

void fragment() {
	vec2 u = pix / groesse;
	int art = 3;
	vec3 p;
	vec3 d;
	vec3 l1;
	vec3 l2;
	vec3 l3;
	int n = 48;
	float len = 1.3;
	if (teil == 0) {
		float r = u.y * 3.0;
		art = int(clamp(floor(r), 0.0, 2.0));
		p = vec3(u.x * 4.0, 1.0 - fract(r), -0.62);
		d = vec3(0.0, 0.0, 1.0);
		l1 = normalize(vec3(0.0, 1.0, -0.35));
		l2 = normalize(vec3(-1.0, 0.25, -0.45));
		l3 = normalize(vec3(1.0, 0.25, -0.45));
		len = 1.2;
	} else {
		p = vec3(u.x, 0.0, u.y);
		d = vec3(0.0, 1.0, 0.0);
		l1 = d;
		l2 = normalize(vec3(1.0, 0.45, 0.0));
		l3 = normalize(vec3(0.0, 0.45, 1.0));
		n = 32;
		len = 0.36;
	}
	float dt = len / float(n);
	float T = 1.0;
	vec3 acc = vec3(0.0);
	float jit = 0.5 + (h13(vec3(floor(pix), 3.0)) - 0.5) * 0.45;
	float sig = teil == 0 ? 46.0 : 42.0;
	for (int i = 0; i < 48; i++) {
		if (i >= n || T < 0.02) {
			break;
		}
		vec3 q = p + d * (float(i) + jit) * dt;
		float de = dens(q, art, true);
		if (de > 0.01) {
			vec3 l = vec3(licht(q, l1, art, sig * 0.42), licht(q, l2, art, sig * 0.42), licht(q, l3, art, sig * 0.42));
			float a = 1.0 - exp(-de * sig * dt);
			acc += T * a * l;
			T *= 1.0 - a;
		}
	}
	float al = 1.0 - T;
	COLOR = vec4(al, acc / max(al, 0.02));
}
