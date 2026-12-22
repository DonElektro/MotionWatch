// Grafik Schritt 3 «Boden» (Besitzer 21.12.2026: Fels, Gras, Geröll und Erde mit Foto-Texturen, gemischt nach Steilheit):
// CC0-Materialien von ambientCG (texturen/boden_*.jpg, werkzeuge/boden_texturen.py, Quellen in texturen/QUELLEN.txt) mit
// Farbe UND Relief (Normale) UND Höhe (*_nh.jpg: R, G = Normale, B = Höhe). Gebraucht von bergtal_boden.gdshader (Bergtal,
// Grossvater, «Verschollen im Bergtal», Abenteuer-Kit). relief = 0: nichts davon läuft (Lite, Web, Qualität «einfach»,
// Schalter «Foto-Texturen» aus) - es wird keine dieser Texturen gelesen.
uniform float relief = 0.0;
// Lite / Pi / Web / «einfach»: OHNE «#define RELIEF» gibt es diese acht Texturen im Shader gar nicht (die Namen zeigen auf
// noise_tex) - gleich viele Textur-Plätze wie vor Schritt 3 (kleine Grafikchips haben nur 16 bis 24). Mit «#define RELIEF»
// (bergtal_texturen.gd relief() setzt die Variante, fels_objekt.gdshader immer) sind sie da.
#ifdef RELIEF
uniform sampler2D t_kalk : source_color, repeat_enable, filter_linear_mipmap_anisotropic;      // Rock026
uniform sampler2D t_kalk_nh : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D t_schutt : source_color, repeat_enable, filter_linear_mipmap_anisotropic;    // Gravel020
uniform sampler2D t_schutt_nh : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D t_erde : source_color, repeat_enable, filter_linear_mipmap_anisotropic;      // Ground085
uniform sampler2D t_erde_nh : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D t_rasen : source_color, repeat_enable, filter_linear_mipmap_anisotropic;     // Ground037
uniform sampler2D t_rasen_nh : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
#else
#define t_kalk noise_tex
#define t_kalk_nh noise_tex
#define t_schutt noise_tex
#define t_schutt_nh noise_tex
#define t_erde noise_tex
#define t_erde_nh noise_tex
#define t_rasen noise_tex
#define t_rasen_nh noise_tex
#endif

// two copies with an offset per patch (index k from the noise), soft blend - colour and normal/height with the same offsets
// (no turn: the normal would have to turn with it). Returns the colour; nh gets normal (xy, -1..1) and height (z).
vec3 rf_pair(sampler2D ta, sampler2D tn, vec2 uv, vec2 dx, vec2 dy, float k, out vec3 nh) {
	float l = k * 8.0;
	float ia = floor(l);
	float f = smoothstep(0.25, 0.75, fract(l));
	vec2 oa = sin(vec2(3.0, 7.0) * ia);
	vec2 ob = sin(vec2(3.0, 7.0) * (ia + 1.0));
	vec3 na = textureGrad(tn, uv + oa, dx, dy).rgb;
	vec3 nb = textureGrad(tn, uv + ob, dx, dy).rgb;
	// height decides where the two copies meet (stones stay whole)
	float t = clamp(f + (nb.z - na.z) * 0.6 * f * (1.0 - f) * 4.0, 0.0, 1.0);
	nh = mix(na, nb, t);
	nh.xy = nh.xy * 2.0 - 1.0;
	return mix(textureGrad(ta, uv + oa, dx, dy).rgb, textureGrad(ta, uv + ob, dx, dy).rgb, t);
}

// mean colour of a texture (its smallest mip level), so photo / mean = 1 on average
vec3 rf_mean(sampler2D t) {
	return max(textureLod(t, vec2(0.5), 12.0).rgb, vec3(0.01));
}

// blend b over a by weight w, with the heights: where b is higher it shows first (stones out of the grass, grass in the
// cracks); sharp = width of the edge
float rf_hb(float w, float ha, float hb, float sharp) {
	return smoothstep(0.5 - sharp, 0.5 + sharp, w + (hb - ha) * 0.5 * (1.0 - abs(w * 2.0 - 1.0)) * 1.6);
}

// a material from three sides (x, y, z) - no stretching on steep ground (rock walls, earth on banks). n = the normal that
// decides the weights (the geometric one near the camera), tint = the colour it gets. Writes the normal offset into dn
// (valley coordinates) and the height into h. px, py: dFdx / dFdy of p (taken outside the branches).
vec3 rf_tri(sampler2D ta, sampler2D tn, vec3 p, vec3 px, vec3 py, vec3 n, float sc, float tk, vec3 tint, out vec3 dn, out float h) {
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 mn = rf_mean(ta);
	vec3 col = vec3(0.0);
	dn = vec3(0.0);
	h = 0.0;
	vec3 nh;
	vec2 u;
	if (w.x > 0.02) {
		u = p.zy / sc;
		col += rf_pair(ta, tn, u, px.zy / sc, py.zy / sc, tk, nh) * w.x;
		dn += vec3(0.0, nh.y, nh.x * sign(n.x)) * w.x;
		h += nh.z * w.x;
	}
	if (w.y > 0.02) {
		u = p.xz / sc;
		col += rf_pair(ta, tn, u, px.xz / sc, py.xz / sc, tk + 0.3, nh) * w.y;
		dn += vec3(nh.x, 0.0, -nh.y) * w.y;
		h += nh.z * w.y;
	}
	if (w.z > 0.02) {
		u = p.xy / sc;
		col += rf_pair(ta, tn, u, px.xy / sc, py.xy / sc, tk + 0.6, nh) * w.z;
		dn += vec3(nh.x * sign(n.z), nh.y, 0.0) * w.z;
		h += nh.z * w.z;
	}
	return tint * col / mn;
}

vec3 rf_rock(vec3 p, vec3 px, vec3 py, vec3 n, float sc, float tk, vec3 tint, out vec3 dn, out float h) {
	return rf_tri(t_kalk, t_kalk_nh, p, px, py, n, sc, tk, tint, dn, h);
}

// a flat material seen from above (meadow soil, scree, earth): colour normalised by its mean × tint, normal offset (valley)
vec3 rf_flat(sampler2D ta, sampler2D tn, vec2 xz, vec2 gx, vec2 gy, float sc, float k, vec3 tint, float own, out vec3 dn, out float h) {
	vec3 nh;
	vec2 u = xz / sc;
	vec3 t = rf_pair(ta, tn, u, gx / sc, gy / sc, k, nh);
	dn = vec3(nh.x, 0.0, -nh.y);
	h = nh.z;
	vec3 m = rf_mean(ta);
	vec3 r = tint * t / m;
	return mix(r, t * dot(tint, vec3(0.333)) / max(dot(m, vec3(0.333)), 0.01), own);
}
