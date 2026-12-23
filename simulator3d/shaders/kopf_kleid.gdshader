shader_type spatial;
// Kleider der Spielfigur (figur_kopf.gd, koepfe_kleider.py): Stoff dreiseitig nach dem Ort in Ruhe (UV = x, y; UV2.x = z), darum keine
// Nähte und keine Verzerrung. UV2.y = Teil: 1 Jacke (dunkler Schultersattel, Unterarm-Einsatz), 2 Hose (Knieeinsatz), 3 Shirt.
// COLOR.rgb = Verdeckung, COLOR.a = Schatten von Rucksack und Trägern (nur wenn getragen).
render_mode cull_disabled;
uniform vec3 farbe : source_color = vec3(0.5);
uniform vec3 farbe2 : source_color = vec3(0.3);
uniform sampler2D struktur : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D knitter : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float kachel = 0.012;
uniform float relief = 0.0003;
uniform float rauh = 0.92;
uniform float glanz = 0.2;
uniform vec4 masse = vec4(1.36, 0.49, 0.0, 0.0);      // Sattel-Höhe, Knie-Höhe, Knie-Tiefe (z), Rucksack getragen
varying vec3 ort;
varying float teil;

float drei(sampler2D t, vec3 p, vec3 w, float k) {
	return texture(t, p.zy / k).r * w.x + texture(t, p.xz / k).r * w.y + texture(t, p.xy / k).r * w.z;
}

float einsatz(vec3 p, float art, out float naht) {
	float d = 1.0;
	if (art < 1.5) {
		d = p.y - (masse.x + 0.03 * smoothstep(0.02, 0.16, abs(p.x)) - (p.z < 0.0 ? 0.02 : 0.0));
		if (abs(p.x) > 0.19) d = abs(p.x) - 0.36 - 0.12 * (p.y - 1.2);
	} else if (art < 2.5) {
		vec2 q = vec2(p.y - masse.y + 0.02, (p.z - masse.z - 0.012) * 1.0);
		d = min(0.088 - abs(q.x), q.y);
	} else {
		d = -1.0;
	}
	naht = smoothstep(0.0024, 0.0008, abs(d)) + 0.8 * smoothstep(0.0011, 0.0004, abs(d + 0.0045));
	return smoothstep(-0.0006, 0.0006, d);
}

float hoehe(vec3 p, vec3 w, float fern) {
	float n;
	einsatz(p, teil, n);
	return (drei(struktur, p, w, kachel) * relief) * (1.0 - fern) + drei(knitter, p, w, 0.23) * 0.0019 + drei(knitter, p.yzx, w.yzx, 0.09) * 0.0004 - n * 0.0006;
}

void vertex() {
	ort = vec3(UV, UV2.x);
	teil = UV2.y;
}

void fragment() {
#ifdef EINFACH
	float n;
	float e = einsatz(ort, teil, n);
	vec3 c = mix(farbe, farbe2, e) * (1.0 - 0.3 * clamp(n, 0.0, 1.0));
#else
	vec3 ox = dFdx(ort), oy = dFdy(ort);
	vec3 w = pow(abs(normalize(cross(ox, oy) + vec3(1e-9))), vec3(3.0));
	w /= w.x + w.y + w.z;
	float fern = smoothstep(0.25, 0.8, max(length(ox), length(oy)) / kachel);
	float h0 = hoehe(ort, w, fern);
	float hx, hy;
	if (max(length(ox), length(oy)) < 0.0009) {             // nah: genau; weiter weg: billig (ein Drittel der Bildzugriffe)
		hx = hoehe(ort + ox, w, fern) - h0;
		hy = hoehe(ort + oy, w, fern) - h0;
	} else {
		hx = dFdx(h0);
		hy = dFdy(h0);
	}
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX);
	vec3 r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx);
	float det = dot(dx, r1);
	NORMAL = normalize(abs(det) * NORMAL - sign(det) * (hx * r1 + hy * r2));
	float n;
	float e = einsatz(ort, teil, n);
	vec3 c = mix(farbe, farbe2, e);
	float g = drei(knitter, ort, w, 0.23);
	c *= mix(0.95, 1.04, g) * (1.0 - 0.35 * clamp(n, 0.0, 1.0));
	c *= mix(mix(0.80, 1.08, drei(struktur, ort, w, kachel)), 0.97, fern);
#endif
	float ao = COLOR.r * mix(1.0, COLOR.a, masse.w);
	c *= mix(0.35, 1.0, ao);
	// ohne Sonne plastisch (wie kopf_haut)
	vec3 nw = (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
	c *= mix(0.72, 1.06, smoothstep(-0.9, 0.75, nw.y + 0.25 * dot(NORMAL, vec3(-0.5, 0.3, 0.8))));
	if (!FRONT_FACING) c *= 0.3;
	ALBEDO = c;
	ROUGHNESS = rauh;
	SPECULAR = glanz;
}
