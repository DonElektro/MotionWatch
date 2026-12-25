// Landschaft Kapitel 2, 4 und 5 (schlucht_optik.gd, 23.12.2026): Schlucht, Couloir und Grat in EINEM Netz – steil = der bemooste,
// geschichtete Kalkfels von Kapitel 7 (Rechnung wie k7_fels.gdshader, dort steht mehr dazu), flach = Boden mit Foto-Struktur
// (Rasen, Erde, Geröll; boden_relief.gdshaderinc). Alles in Weltkoordinaten, nichts gestreckt.
// Eckpunkt-Farbe: r = Licht (Nischen, Fuss dunkel), g = Moos-Neigung, b = nass, a = Rasen (0 Geröll … 1 Wiese).
// UV: x = Erde (getretener Weg), y = heller, trockener Rasen (Alpweide oben).
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
#include "res://shaders/boden_relief.gdshaderinc"
uniform vec3 tint = vec3(0.6, 0.5, 0.36);
uniform vec3 warm = vec3(1.3, 1.02, 0.7);     // stains (iron) in the limestone
uniform float moos_k = 1.0;
uniform float hell = 1.0;                      // brightness of the chapter (instead of turning the exposure)
uniform float nur_fels = 0.0;                  // 1: a piece of rock (block, slab, step): no ground on its flat top, only moss
uniform float deckel = 0.62;                   // the brightest colour (the edge one can grab: more)
uniform float nass_k = 0.0;                    // everything a little damp (the fog of Kapitel 4)
uniform vec3 c_rasen = vec3(0.085, 0.145, 0.028);
uniform vec3 c_weide = vec3(0.185, 0.215, 0.06);
uniform vec3 c_erde = vec3(0.17, 0.115, 0.06);
uniform vec3 c_kies = vec3(0.3, 0.255, 0.18);
uniform float snow_amount = 0.0;
uniform float wet = 0.0;

varying vec3 wp;
varying vec3 wn;

float no3(vec3 p, vec3 w) {          // noise from the sides that count (most places: one or two of three)
	float r = 0.0;
	if (w.x > 0.0) { r += textureLod(noise_tex, p.zy, 0.0).r * w.x; }
	if (w.y > 0.0) { r += textureLod(noise_tex, p.xz, 0.0).r * w.y; }
	if (w.z > 0.0) { r += textureLod(noise_tex, p.xy, 0.0).r * w.z; }
	return r;
}

// the photo from one side only once instead of two blended copies: from about 14 m on nobody sees that it repeats, half the reading
vec3 s_rock(vec3 p, vec3 px, vec3 py, vec3 n, float sc, vec3 tn, out vec3 dn, out float h) {
	vec3 a = abs(n);
	vec3 nh;
	vec3 c;
	if (a.y > a.x && a.y > a.z) {
		c = textureGrad(t_kalk, p.xz / sc, px.xz / sc, py.xz / sc).rgb;
		nh = textureGrad(t_kalk_nh, p.xz / sc, px.xz / sc, py.xz / sc).rgb;
		dn = vec3(nh.x * 2.0 - 1.0, 0.0, 1.0 - nh.y * 2.0);
	} else if (a.x > a.z) {
		c = textureGrad(t_kalk, p.zy / sc, px.zy / sc, py.zy / sc).rgb;
		nh = textureGrad(t_kalk_nh, p.zy / sc, px.zy / sc, py.zy / sc).rgb;
		dn = vec3(0.0, nh.y * 2.0 - 1.0, (nh.x * 2.0 - 1.0) * sign(n.x));
	} else {
		c = textureGrad(t_kalk, p.xy / sc, px.xy / sc, py.xy / sc).rgb;
		nh = textureGrad(t_kalk_nh, p.xy / sc, px.xy / sc, py.xy / sc).rgb;
		dn = vec3((nh.x * 2.0 - 1.0) * sign(n.z), nh.y * 2.0 - 1.0, 0.0);
	}
	h = nh.z;
	return tn * c / rf_mean(t_kalk);
}

vec3 s_flat(sampler2D ta, sampler2D tn, vec2 xz, vec2 gx, vec2 gy, float sc, vec3 to, out vec3 dn, out float h) {
	vec3 nh = textureGrad(tn, xz / sc, gx / sc, gy / sc).rgb;
	dn = vec3(nh.x * 2.0 - 1.0, 0.0, 1.0 - nh.y * 2.0);
	h = nh.z;
	return to * textureGrad(ta, xz / sc, gx / sc, gy / sc).rgb / rf_mean(ta);
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 px = dFdx(wp);
	vec3 py = dFdy(wp);
	vec3 n = normalize(wn);
	vec3 gn = cross(px, py);
	float gl = length(gn);
	if (gl > 1e-12) {
		gn /= gl;
		gn *= dot(gn, n) < 0.0 ? -1.0 : 1.0;
		n = normalize(mix(n, gn, 0.25));
	}
	vec3 w = max(pow(abs(n), vec3(5.0)) - 0.03, vec3(0.0));
	w /= w.x + w.y + w.z;
	vec3 ns = sign(n) * pow(abs(n), vec3(1.6));                  // sharper weights for the photo: fewer sides to read
	float pix = max(length(px), length(py));
	bool fern = min(length(px), length(py)) > 0.022;
	float gross = no3(wp * 0.021, w);
	float mid = no3(wp * 0.11 + 0.3, w);
	float fein = no3(wp * 0.63 + 0.7, w);
	float steil = max(1.0 - smoothstep(0.62, 0.82, n.y + (mid - 0.5) * 0.22), nur_fels);
	vec3 fels = vec3(0.0);
	vec3 boden = vec3(0.0);
	vec3 df = vec3(0.0);
	vec3 db = vec3(0.0);
	float hf = 0.5;
	float hb = 0.5;
	float nf = 0.0;
	float moos = 0.0;
	if (steil > 0.01) {
		float yy = wp.y * 0.55 + gross * 3.2 + mid * 0.7;
		float bank = texture(noise_tex, vec2(yy * 0.047, 0.37)).r;
		float fuge = smoothstep(0.42, 0.5, abs(fract(yy * 0.45) - 0.5)) * smoothstep(0.35, 0.6, mid + 0.15);
		vec3 t = tint * mix(vec3(0.72, 0.76, 0.84), vec3(1.24, 1.1, 0.9), smoothstep(0.28, 0.72, bank * 0.6 + gross * 0.4));
		t = mix(t, t * warm, smoothstep(0.5, 0.7, gross) * 0.65);
		hf = fein;
		if (relief > 0.5) {
			if (fern) {
				fels = s_rock(wp, px, py, n, 4.6, t, df, hf);
			} else {
				fels = rf_rock(wp, px, py, ns, 4.6, mid, t, df, hf);
			}
			fels = t * pow(max(fels / t, vec3(0.001)), vec3(0.8));
		} else {
			fels = t * (0.55 + 0.9 * fein);
		}
		fels *= mix(0.72, 1.2, mid) * (1.0 - 0.45 * fuge);
		vec2 suv = abs(n.x) > abs(n.z) ? wp.zy : wp.xy;
		float streif = texture(noise_tex, suv * vec2(0.19, 0.012) + 0.13).r;
		nf = clamp(smoothstep(0.58, 0.72, streif) * 0.55 * (1.0 - w.y) + COLOR.b, 0.0, 1.0);
		fels *= mix(vec3(1.0), vec3(0.5, 0.52, 0.5), nf);
		float auf = smoothstep(0.2, 0.66, n.y + (hf - 0.5) * 0.45 + (mid - 0.5) * 0.4);
		float haengt = smoothstep(0.6, 0.76, texture(noise_tex, suv * vec2(0.27, 0.05) + 0.61).r + (COLOR.g - 0.5) * 0.35 + (hf - 0.5) * 0.15);
		float fl = smoothstep(0.52, 0.68, mid * 0.55 + gross * 0.25 + fein * 0.2 + (COLOR.g - 0.5) * 0.55);
		moos = clamp(auf * (0.4 + 0.6 * COLOR.g) + haengt * 0.7 + fl * 0.75 + fuge * 0.3, 0.0, 1.0) * moos_k;
		moos *= mix(1.0, smoothstep(0.25, 0.55, hf + 0.25 * moos), 0.5);
		float nah = 1.0 - smoothstep(0.012, 0.05, pix);
		float pol = 0.5;
		float hal = 0.5;
		if (nah > 0.0 && moos > 0.02) {
			pol = no3(wp * 1.9 + 0.2, w);
			hal = no3(wp * 6.3 + 0.4, w);
		}
		vec3 mc = mix(vec3(0.07, 0.115, 0.03), vec3(0.155, 0.195, 0.05), smoothstep(0.3, 0.75, fein * 0.6 + gross * 0.4)) * (0.72 + 0.6 * hf);
		mc *= mix(1.0, 0.35 + 0.75 * smoothstep(0.25, 0.7, pol) + 0.6 * smoothstep(0.35, 0.75, hal), 0.35 + 0.65 * nah);
		fels = mix(fels, mc, moos * 0.92);
		fels *= mix(0.6, 1.08, smoothstep(0.1, 0.75, hf));
		df += (vec3(pol, hal, 0.5) - 0.5) * 1.5 * moos * nah;
		df *= 1.25 - 0.6 * moos;
	}
	if (steil < 0.99) {
		float ra = COLOR.a + (fein - 0.5) * 0.7 + (mid - 0.5) * 0.5;      // the meadow frays into the scree
		float er = UV.x + (fein - 0.5) * 0.5;
		vec3 cr = mix(c_rasen, c_weide, clamp(UV.y + (mid - 0.5) * 1.6, 0.0, 1.0));
		vec3 cr2 = cr * (0.75 + 0.5 * fein);
		vec3 ck = c_kies * mix(0.75, 1.15, mid);
		float r_an = smoothstep(0.38, 0.62, ra);
		float e_an = smoothstep(0.35, 0.65, er);
		if (relief > 0.5) {
			vec3 d1;
			vec3 d2;
			float h1;
			float h2;
			vec3 k = ck;
			vec3 g = cr;
			d1 = vec3(0.0);
			d2 = vec3(0.0);
			h1 = 0.5;
			h2 = 0.5;
			if (ra < 0.97) {
				if (fern) { k = s_flat(t_schutt, t_schutt_nh, wp.xz, px.xz, py.xz, 1.9, ck, d1, h1); } else { k = rf_flat(t_schutt, t_schutt_nh, wp.xz, px.xz, py.xz, 1.9, mid, ck, 0.2, d1, h1); }
			}
			if (ra > 0.03) {
				if (fern) { g = s_flat(t_rasen, t_rasen_nh, wp.xz, px.xz, py.xz, 1.7, cr, d2, h2); } else { g = rf_flat(t_rasen, t_rasen_nh, wp.xz, px.xz, py.xz, 1.7, mid, cr, 0.15, d2, h2); }
			}
			r_an = rf_hb(clamp(ra, 0.0, 1.0), h1, h2, 0.16);
			boden = mix(k, g * (0.75 + 0.5 * fein), r_an);
			db = mix(d1, d2 * 0.8, r_an);
			hb = mix(h1, h2, r_an);
			if (e_an > 0.01) {
				vec3 d3;
				float h3;
				vec3 e = rf_flat(t_erde, t_erde_nh, wp.xz, px.xz, py.xz, 2.1, mid, c_erde, 0.2, d3, h3);
				boden = mix(boden, e, e_an);
				db = mix(db, d3, e_an);
				hb = mix(hb, h3, e_an);
			}
		} else {
			boden = mix(mix(ck, cr2, r_an), c_erde * (0.7 + 0.6 * fein), e_an);
		}
		boden *= mix(0.72, 1.08, smoothstep(0.1, 0.7, hb));
		boden *= mix(vec3(1.0), vec3(0.52, 0.5, 0.48), COLOR.b * (1.0 - 0.5 * r_an));
	}
	float s = rf_hb(steil, hb, hf, 0.2);
	vec3 col = mix(boden, fels, s);
	vec3 dk = mix(db, df, s);
	float na = max(mix(COLOR.b * 0.8, nf, s), nass_k * (0.6 + 0.8 * mid));
	col *= 1.0 - 0.22 * nass_k;
	col *= COLOR.r * hell;
	// at night «hell» is 2 to 3: the light rock hit the limit «deckel» everywhere and became one flat blue surface (Kapitel 5, 24.12.2026).
	// Bright colours are bent softly towards the limit there, so stone, joints and stains stay to be seen; by day nothing changes
	// (only above 0.35, towards a slightly higher limit: the middle tones and with them the night stay as bright as they were)
	float ueber = smoothstep(1.5, 2.1, hell);
	float grenze = mix(deckel, min(deckel * 1.35, 0.95), ueber);
	if (ueber > 0.0) {
		float l = max(max(col.r, col.g), max(col.b, 0.001));
		float e = max(l - 0.35, 0.0);
		col *= mix(1.0, (min(l, 0.35) + e / (1.0 + e / (grenze - 0.35))) / l, ueber);
	}
	col = mix(col, vec3(0.9, 0.92, 0.95), snow_amount * smoothstep(0.4, 0.8, n.y));
	vec3 nw = normalize(n + dk + vec3(0.0, 0.12, 0.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ALBEDO = clamp(col, 0.0, grenze) * (1.0 - 0.3 * wet);
	// (in the rain the whole white sky mirrored in the walls: wet rock is dark here, only a little glossy)
	ROUGHNESS = mix(0.93, 0.62, clamp(max(na * 0.8, wet), 0.0, 1.0));
	SPECULAR = 0.12;
	AO = mix(0.45, 1.0, COLOR.r);
	AO_LIGHT_AFFECT = 0.0;
}
