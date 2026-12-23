shader_type spatial;
// Kopfbedeckungen der Spielfigur (figur_kopf.gd): Farbe frei, Struktur aus einem kachelnden Höhenbild (UV in Metern), Nähte.
// art: 0 schlicht, 1 gestrickt mit Muster, 2 Krempe (Steppnähte rundum), 3 Cap (sechs Bahnen), 4 Schirm (Steppnähte gebogen)
render_mode cull_disabled;
uniform vec3 farbe : source_color = vec3(0.5);
uniform vec3 farbe2 : source_color = vec3(0.9);
uniform sampler2D struktur : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D muster : filter_nearest, repeat_enable;
uniform vec2 kachel = vec2(0.01);
uniform float relief = 0.001;
uniform float rauh = 0.95;
uniform float metall = 0.0;
uniform float glanz = 0.2;
uniform float flaum = 0.0;
uniform int art = 0;
uniform vec3 leuchten : source_color = vec3(0.0);
uniform float leucht_kraft = 0.0;

float h_naht(vec2 uv, vec2 uv2, out float faden) {
	faden = 0.0;
	float n = 0.0;
	if (art == 2 || art == 4) {
		float v = art == 2 ? uv.y : uv2.y;
		float ab = art == 2 ? 0.0085 : 0.0095;
		float q = abs(fract(v / ab) - 0.5) * ab;
		float bei = smoothstep(0.0016, 0.0004, q);
		faden = smoothstep(0.0006, 0.0003, q) * step(0.22, fract(uv.x / 0.0042));
		if (art == 4) faden *= step(uv2.y, 0.4) * step(0.004, uv2.y);
		if (art == 4) bei *= step(uv2.y, 0.4) * step(0.004, uv2.y);
		n = -bei * 0.0007 + faden * 0.0005;
	} else if (art == 3) {
		float p = abs(fract(uv2.x * 6.0 + 0.5) - 0.5) / 6.0 * 0.6 * max(0.02, 1.0 - smoothstep(0.0, 0.17, uv.y));
		n = -smoothstep(0.0012, 0.0, p) * 0.0011;
		float q = abs(p - 0.0042);
		faden = smoothstep(0.0006, 0.0002, q) * step(0.25, fract(uv.y / 0.004));
		n += faden * 0.0004 - smoothstep(0.0012, 0.0003, q) * 0.0003;
		float r = abs(uv2.y - 0.009);
		float f2 = smoothstep(0.0006, 0.0002, r) * step(0.25, fract(uv.x / 0.004));
		faden = max(faden, f2);
		n += f2 * 0.0004;
	}
	return n;
}

void fragment() {
	vec2 k = UV / kachel;
	float fern = smoothstep(0.25, 0.9, max(length(dFdx(k)), length(dFdy(k))));
	float faden;
	float h0 = texture(struktur, k).r;
	float n0 = h_naht(UV, UV2, faden);
#ifndef EINFACH
	vec2 ux = dFdx(UV), uy = dFdy(UV);
	vec2 u2x = dFdx(UV2), u2y = dFdy(UV2);
	float f_;
	float hx = (texture(struktur, (UV + ux) / kachel).r - h0) * relief * (1.0 - fern) + h_naht(UV + ux, UV2 + u2x, f_) - n0;
	float hy = (texture(struktur, (UV + uy) / kachel).r - h0) * relief * (1.0 - fern) + h_naht(UV + uy, UV2 + u2y, f_) - n0;
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX);
	vec3 r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx);
	float det = dot(dx, r1);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (hx * r1 + hy * r2));
#endif
	if (art == 5 && h0 < 0.35 && fern < 0.7) discard;         // Netz
	vec3 c = farbe;
	if (art == 1) {
		vec2 z = floor(k * vec2(1.0, 1.0));
		vec2 zelle = vec2(z.x + 0.5, z.y + 0.5) / vec2(24.0, 32.0);
		float m = z.y >= 32.0 ? 0.0 : texture(muster, vec2(zelle.x, 1.0 - zelle.y)).r;
		c = mix(c, farbe2, step(0.5, m));
	}
	c = mix(c, art == 3 || art == 4 ? mix(farbe, vec3(1.0), 0.35) : farbe2, faden * 0.75);
	c *= mix(mix(0.42, 1.12, h0), 0.86, max(fern, 1.0 - clamp(relief * 1200.0, 0.0, 1.0)));
	ALBEDO = c * COLOR.rgb;
	ROUGHNESS = rauh;
	SPECULAR = glanz;
	METALLIC = metall;
	float rd = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	ALBEDO += farbe * rd * flaum * COLOR.rgb;
	EMISSION = leuchten * leucht_kraft * COLOR.rgb;
}
