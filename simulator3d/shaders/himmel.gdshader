// «Neuer Himmel» (himmel.gd): eine Fläche ganz hinten im Bild, vor dem alten Himmel (sky.gdshader läuft dahinter unverändert weiter
// und liefert das Umgebungslicht). Liegt auf den Ebenen der Helfer und der Fotos: die Kameras von MoveEye und das Wärmebild sehen sie nie.
// Wolken aus zwei beim Start gerechneten Bildern (himmel_backen.gdshader), 2 bis 4 Textur-Zugriffe pro Punkt, keine langen Schleifen:
//   * Wolken in der Ferne, von der Seite: vier Reihen hintereinander, je weiter weg, desto tiefer, kleiner und dunstiger
//   * Wolken über dem Kopf, von unten: ein Feld, das mit dem Wind zieht
// Regen: dunkle Decke, tiefe Fetzen, Schleier in der Ferne · Gewitter: Türme · Schnee: helle Decke · Nebel: grau.
shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled, depth_draw_opaque;

#include "res://shaders/himmel_teile.gdshaderinc"

uniform sampler2D streifen : repeat_enable, filter_linear_mipmap, hint_default_transparent;
uniform sampler2D feld : repeat_enable, filter_linear_mipmap, hint_default_transparent;
uniform float gl = 1.0;                   // 1 = OpenGL (Tiefe -1 … 1), 0 = Vulkan (0 … 1)
uniform vec3 himmel_licht : source_color = vec3(0.5, 0.6, 0.8);
uniform vec3 boden_licht : source_color = vec3(0.3);
uniform vec3 glut : source_color = vec3(0.0);        // Abend- / Morgenrot von unten auf den Wolken
uniform vec3 nebel_farbe : source_color = vec3(0.7);
uniform float nebel_k = 0.35;             // so stark deckt der Dunst den Himmel (fog_sky_affect)
uniform float nebel = 0.0;                // 1 = Nebel: nur noch grau
uniform float wolken_da = 0.0;            // 0, bis die Bilder gerechnet sind
uniform float menge = 0.4;                // wie viele der Wolken da sind
uniform float bank = 0.0;                 // 0 = lose Haufenwolken, 1 = breite Bänke
uniform float decke = 0.0;                // geschlossene Decke (Regen, Schnee)
uniform float decke_hell = 1.0;
uniform float decke_form = 0.5;           // wie stark sich die Decke zeichnet
uniform float fetzen = 0.0;               // tiefe, dunkle Wolken unter der Decke
uniform float schleier = 0.0;             // Regenschleier in der Ferne
uniform float tuerme = 0.0;               // Gewittertürme am Horizont
uniform float blitz = 0.0;
uniform float weg = 0.0;                  // so weit sind die Wolken gezogen (m)
uniform vec2 wind_dir = vec2(0.94, 0.34);
uniform float kontrast = 1.0;
uniform bool leicht = false;              // «einfach» / Lite: ohne die feinen Ränder über dem Kopf
uniform float rot = 0.0;                  // Abend- / Morgenrot am Himmel (0 … 1)
uniform float blau = 0.0;                 // blaue Stunde
uniform float ausgleich = 1.0;            // Helligkeit wie beim alten Himmel
uniform float contrails = 0.0;
uniform float rays = 0.0;

varying vec3 blick;

void vertex() {
	// knapp vor «ganz hinten»: Berge und Häuser liegen davor, der alte Himmel dahinter
	POSITION = vec4(VERTEX.xy * 2.0, gl > 0.5 ? -0.9999997 : 1.5e-7, 1.0);
	vec4 v = INV_PROJECTION_MATRIX * vec4(VERTEX.xy * 2.0, 0.5, 1.0);
	blick = mat3(INV_VIEW_MATRIX) * (v.xyz / v.w);
}

// eine Wolke aus dem Bild, beleuchtet: L in der Blickrichtung zerlegt (x rechts, y oben, z von hinten durch die Wolke)
vec3 leuchten(vec4 t, vec3 L, float tief) {
	float wt = max(L.y, 0.0);
	float wl = max(-L.x, 0.0);
	float wr = max(L.x, 0.0);
	float wv = max(-L.z, 0.0);
	float wh = max(L.z, 0.0);
	float vorn = 0.3 + 0.3 * (t.g + t.b + t.a);
	float form = t.g * 0.4 + (t.b + t.a) * 0.3;
	float hinten = 0.08 + 0.72 * form + 0.6 * pow(1.0 - t.r, 3.0);                  // heller Rand im Gegenlicht
	float dir = (wt * t.g + wl * t.b + wr * t.a + wv * vorn + wh * hinten) / (wt + wl + wr + wv + wh + 1e-3);
	dir = mix(0.55, dir, kontrast);
	vec3 amb = mix(boden_licht, himmel_licht, clamp(0.25 + 0.75 * t.g, 0.0, 1.0)) * (0.55 + 0.45 * t.g);
	return sonne_licht * dir * dir * 1.25 + amb * 0.62 + glut * (0.12 + 1.25 * form * form) * (0.7 + 0.3 * tief) * mix(vec3(0.72, 0.5, 0.78), vec3(1.15, 1.0, 0.72), clamp(0.5 + 0.6 * L.z, 0.0, 1.0));
}

// eine Reihe Wolken von der Seite. tb = Höhe der Unterseite (Tangens), gr = Grösse, art = Streifen im Bild
vec4 reihe(float ang, float y, float tb, float gr, float art, float da, float k, float rho, vec3 L) {
	// links und rechts vom Wind ziehen die Wolken in die gleiche Richtung über den Himmel; dort, wo sie herkommen und
	// hingehen, werden die beiden Seiten weich gemischt
	float s = sin(ang);
	float wa = smoothstep(-0.16, 0.16, s);
	vec4 sum = vec4(0.0);
	for (int i = 0; i < 2; i++) {
		float w = i == 0 ? wa : 1.0 - wa;
		if (w < 0.01) {
			continue;
		}
		float sg = i == 0 ? 1.0 : -1.0;
		float u = ang * sg;
		u += u < -1.5707963 ? 6.2831853 : 0.0;
		float x = (u + weg * tb / 1200.0) / (gr * 4.0) + k * 0.37 + float(i) * 0.53;
		float yb = y - tb * (1.0 + 0.1 * sin(x * 1.9 + k * 2.3) + 0.03 * sin(x * 8.7));
		float v = 0.08 + yb / (art > 1.5 ? gr * 1.55 : gr);          // Türme: hoch statt breit
		if (v < 0.03 || v > 0.95) {
			continue;
		}
		float maske = 0.5 + 0.27 * sin(x * 2.399 + k * 2.1) + 0.23 * sin(x * 4.71 + k * 4.3);
		float m = smoothstep(maske - 0.06, maske + 0.1, da);
		if (m < 0.01) {
			continue;
		}
		float lod = max(log2(256.0 * rho / gr), 0.0);
		vec4 t = textureLod(streifen, vec2(x, (art + 1.0 - v) / 3.0), min(lod, 4.0));
		float a = t.r * m * w;
		sum += vec4(leuchten(t, vec3(L.x * sg, L.yz), 1.0 - v) * a, a);
	}
	return sum;
}

void fragment() {
	vec3 d = normalize(blick);
	float rho = max(length(dFdx(d)), length(dFdy(d)));               // Bogenmass pro Bildpunkt (gegen Flimmern)
	float h = d.y;
	vec3 col = himmel_grund(d) + himmel_nacht(d);
	vec3 S = normalize(sonne_dir);
	if (rot > 0.001 || blau > 0.001) {
		// Abend: über der Sonne glüht der Horizont, gegenüber zartes Rosa; danach die blaue Stunde
		float zur = clamp(0.5 + 0.5 * dot(normalize(d.xz + vec2(1e-5)), normalize(S.xz + vec2(1e-5))), 0.0, 1.0);
		float hp = max(h, 0.0);
		float ueber = smoothstep(-0.012, 0.004, h);                       // nicht unter dem Horizont (Spalt am Rand der Wiese)
		vec3 gl_farbe = mix(vec3(0.95, 0.24, 0.05), vec3(0.95, 0.5, 0.2), smoothstep(0.02, 0.3, hp));
		col = mix(col, gl_farbe * 0.85, rot * zur * zur * exp(-hp * 4.2) * 0.8 * ueber);
		col = mix(col, vec3(0.42, 0.2, 0.3), rot * (1.0 - zur) * exp(-hp * 5.0) * 0.55 * ueber);
		col += vec3(0.022, 0.055, 0.17) * blau * (0.55 + 0.45 * hp) * ueber + vec3(0.2, 0.075, 0.03) * blau * zur * zur * exp(-hp * 7.0) * ueber;
	}
	vec3 dunstfarbe = mix(horizon_color * energy, nebel_farbe, 0.3);
	if (sonne_an > 0.0 && rays > 0.001) {
		float sd = dot(d, S);
		if (sd > 0.8) {
			vec3 ax = normalize(cross(S, vec3(0.0, 1.0, 0.0)) + vec3(1e-4));
			vec3 ay = cross(ax, S);
			float an = atan(dot(d, ay), dot(d, ax));
			float st = vnoise(vec2(an * 7.0, 1.3)) * vnoise(vec2(an * 17.0, 4.1));
			col += sonne_farbe * sonne_an * rays * smoothstep(0.82, 0.998, sd) * smoothstep(0.1, 0.6, st) * 0.06 * (1.0 - cloud_cover) * energy;
		}
	}
	if (contrails > 0.001 && h > 0.1) {
		float tr = 0.0;
		for (int k = 0; k < 3; k++) {
			float fk = float(k);
			vec3 n = normalize(vec3(sin(fk * 2.1 + 0.4 + TIME * 0.0004), 0.18 + 0.12 * fk, cos(fk * 2.1 + 0.4 + TIME * 0.0004)));
			float along = vnoise(vec2(dot(d, cross(n, vec3(0.0, 1.0, 0.0))) * 9.0 + fk * 5.0, fk));
			tr += smoothstep(0.0015 + 0.0025 * along, 0.0, abs(dot(d, n))) * smoothstep(0.25, 0.6, along) * (0.6 + 0.2 * fk);
		}
		col = mix(col, sonne_licht * 0.8 + himmel_licht * 0.4, clamp(tr, 0.0, 1.0) * contrails * 0.4 * smoothstep(0.1, 0.3, h));
	}
	if (h > -0.02 && wolken_da > 0.0 && nebel < 0.99) {
		float hl = max(length(d.xz), 1e-3);
		float y = h / hl;
		vec2 f = d.xz / hl;
		float ang = y < 1.0 ? atan(f.x * -wind_dir.y + f.y * wind_dir.x, dot(f, wind_dir)) : 0.0;      // Winkel zur Windrichtung, nach rechts wachsend
		vec3 L = vec3(dot(S.xz, vec2(-f.y, f.x)), S.y, dot(S.xz, f));       // rechts, oben, von hinten
		vec4 vorn = vec4(0.0);                                             // was schon davor liegt (Farbe, Deckung)
		// --- über dem Kopf ---
		float oben = smoothstep(0.3, 0.72, y) * (1.0 - decke);
		if (oben > 0.01) {
			vec2 p = d.xz / h * 0.27 + wind_dir * -weg * 0.000225;
			float ma = 0.5 + 0.3 * sin(p.x * 3.7 + 1.0) * sin(p.y * 3.1 + 2.0) + 0.2 * sin(p.x * 8.3 + p.y * 6.1);
			float md = smoothstep(ma - 0.12, ma + 0.18, menge);
			if (md > 0.01) {
			float lod = min(max(log2(512.0 * 0.27 * rho / (h * h)), 0.0), 5.0);
			vec4 t = textureLod(feld, p, lod);
			float dm = t.r * md;
			if (dm > 0.02) {
				// feine, ausgefranste Ränder: dasselbe Bild nochmals, viel kleiner
				float fein = leicht ? 0.62 : textureLod(feld, p * 3.7 + vec2(0.31, 0.17), min(lod + 1.9, 6.0)).r;
				dm = clamp(dm * 1.5 - (1.0 - fein) * 0.5 * (1.0 - dm * 0.7), 0.0, 1.0);
			}
			float a = smoothstep(0.0, 0.9, dm) * oben;
			if (a > 0.004) {
			float gx = S.x > 0.0 ? t.b : 2.0 * t.g - t.b;
			float gz = S.z > 0.0 ? t.a : 2.0 * t.g - t.a;
			float wx = abs(S.x);
			float wz = abs(S.z);
			float li = clamp((S.y * t.g + wx * gx + wz * gz) / (max(S.y, 0.0) + wx + wz + 1e-3), 0.0, 1.0);
			float nah = pow(max(dot(d, S), 0.0), 8.0);
			li = mix(0.55, li, kontrast);
			vec3 c = sonne_licht * li * (0.8 + 0.45 * nah * (1.0 - t.r * 0.6)) + mix(boden_licht, himmel_licht, 0.55) * (0.4 + 0.25 * t.g) + glut * (0.15 + 0.95 * li * li) * mix(vec3(0.72, 0.5, 0.78), vec3(1.15, 1.0, 0.72), clamp(0.5 + 0.6 * dot(d.xz, S.xz), 0.0, 1.0));
			vorn = vec4(c * a, a);
			}
			}
		}
		// --- in der Ferne: vorne (hoch) nach hinten (tief) ---
		if (y < 0.95 && decke < 0.99) {
			for (int k = 0; k < 4; k++) {
				float tb = k == 0 ? 0.36 : (k == 1 ? 0.2 : (k == 2 ? 0.1 : 0.043));
				float gr = tb * (k == 0 ? 1.5 : (k == 1 ? 1.15 : (k == 2 ? 1.8 : 1.7)));
				float y0 = tb * 0.7 - 0.05 * gr;
				if (y < y0 || y > tb * 1.3 + gr * 0.8 || vorn.a > 0.98) {
					continue;
				}
				float art = bank > 0.5 ? (k == 1 || k == 3 ? 0.0 : 1.0) : 0.0;
				vec4 r = reihe(ang, y, tb, gr, art, k == 0 && bank > 0.5 ? menge * 0.8 : menge, float(k), rho, L);
				float fern = k == 0 ? 0.05 : (k == 1 ? 0.14 : (k == 2 ? 0.32 : 0.58));   // Dunst der Ferne
				r.rgb = mix(r.rgb, dunstfarbe * r.a, fern);
				r *= (1.0 - decke) * (k == 0 ? 1.0 - smoothstep(0.68, 0.95, y) : 1.0);
				vorn += r * (1.0 - vorn.a);
			}
		}
		if (vorn.a > 0.0) {
			col = mix(col, vorn.rgb / vorn.a, vorn.a * wolken_da * smoothstep(0.0, 0.04, h));
		}
		// --- geschlossene Decke ---
		if (decke > 0.01) {
			float hd = max(h, 0.0) + 0.09;
			vec2 p = d.xz / hd * 0.13 + wind_dir * -weg * 0.0003;
			float lod = max(log2(512.0 * 0.13 * rho / (hd * hd)), 0.0);
			vec4 t = textureLod(feld, p, min(lod, 6.0));
			vec4 t2 = textureLod(feld, p.yx * 0.37 + vec2(0.3, 0.1), max(min(lod, 6.0) - 1.4, 0.0));
			float form = (mix(1.0, t.g, t.r) - 0.72) * 0.75 + (mix(1.0, t2.g, t2.r) - 0.72) * 0.9;
			form *= smoothstep(-0.02, 0.22, h);
			vec3 grau = mix(horizon_color, top_color, smoothstep(0.0, 0.6, h) * 0.6) * energy;
			vec3 dc = grau * decke_hell * (1.0 + form * decke_form) * mix(1.12, 0.9, smoothstep(0.0, 0.5, h));
			dc += blitz * vec3(0.5, 0.55, 0.7) * (0.35 + 0.65 * t.g);
			// Gewitter: am Horizont ist es heller, davor stehen die Türme
			if (tuerme > 0.01) {
				float band = 1.0 - smoothstep(0.25, 0.8, y + 0.12 * (t2.g - 0.5));
				dc = mix(dc, dunstfarbe * vec3(0.92, 0.98, 1.05), band * 0.85 * tuerme);
				if (y < 0.9) {
					vec4 r = reihe(ang, y, 0.09, 0.52, 2.0, 0.85, 5.0, rho, L);
					if (r.a > 0.003) {
						vec3 rc = r.rgb / r.a;
						float hoch = smoothstep(0.1, 0.55, y);
						float lum = dot(rc, vec3(0.3, 0.5, 0.2));
						rc = mix(vec3(lum), rc, 0.6) * mix(0.4, 0.9, hoch) + blitz * vec3(0.7, 0.75, 1.0) * (0.3 + lum);
						dc = mix(dc, rc, r.a * 0.97 * tuerme);
					}
				}
			}
			// tiefe, dunkle Fetzen unter der Decke
			if (fetzen > 0.01 && y < 1.0) {
				for (int k = 0; k < 2; k++) {
					float tb = k == 0 ? 0.42 : 0.26;
					vec4 r = reihe(ang, y, tb, tb * (k == 0 ? 1.3 : 1.5), 1.0, k == 0 ? 0.55 : 0.8, float(k) + 7.0, rho, L);
					if (r.a > 0.003) {
						float lum = dot(r.rgb / r.a, vec3(0.3, 0.5, 0.2));
						dc = mix(dc, grau * decke_hell * (0.3 + 0.6 * lum) + blitz * 0.25, r.a * fetzen * (k == 0 ? 0.85 : 0.7) * (1.0 - tuerme * 0.8));
					}
				}
			}
			// Regenschleier: schräge graue Bahnen in einzelnen Richtungen
			if (schleier > 0.01 && y < 0.5) {
				float q = ang + y * 0.35;
				float b = 0.5 + 0.28 * sin(q * 5.0 + 0.7) + 0.22 * sin(q * 11.0 + 2.0);
				float str = 0.82 + 0.18 * sin(q * 90.0 + 3.0 * sin(q * 23.0)) * sin(q * 37.0);
				float vs = smoothstep(0.42, 0.85, b) * str * (1.0 - smoothstep(0.24, 0.46, y));
				dc = mix(dc, grau * decke_hell * 0.62 + blitz * 0.2, vs * schleier * 0.75);
			}
			// Regen und Schnee in der Luft: zum Horizont hin wird alles so grau wie die fernen Berge
			dc = mix(dc, nebel_farbe, (1.0 - smoothstep(0.17, mix(0.52, 0.3, tuerme), y)) * 0.96);
			col = mix(col, dc, decke * wolken_da);
		}
	}
	col *= ausgleich;
	col = mix(col, mix(nebel_farbe, dunstfarbe, 0.25), nebel_k * (1.0 - 0.75 * max(rot, blau)));                 // Dunst wie beim alten Himmel
	col = mix(col, nebel_farbe * (0.96 + 0.16 * smoothstep(0.0, 0.8, h)), nebel);
	ALBEDO = max(col, vec3(0.0));
}
