// Schneeflocken im Fenster (Nr. haeuser-3, Punkt 2; scripts/schnee.gd): ein Netz aus Vierecken, die Grafikkarte bewegt sie.
// Drei Grössen in drei umlaufenden Kästen um die Kamera: nah gross und weich, Mitte normal, fern fein.
// Vierte Art: Schneefegen, feine Körner, die 0 bis 30 cm über der Schneefläche mit dem Wind treiben (Höhe aus karte, wie
// schnee_flaeche.gdshader).
// VERTEX = Zufall 0 … 1 (Ort), UV = Ecke, UV2 = (Grösse 0 / 1 / 2, 3 = Fegen, + Zufall · 0,99, Zufall)
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform vec3 weg[4];                         // aufsummierter Weg je Kasten (Wind und Fall), schon umlaufend
uniform vec3 kasten[4];
uniform vec3 auge = vec3(0.0);
uniform vec3 bahn = vec3(0.0, -1.0, 0.0);    // Richtung und Tempo: kleine Streckung
uniform float zeit = 0.0;
uniform float wirbel = 0.2;
uniform float menge = 1.0;                  // Anteil der fallenden Flocken, die gezeichnet werden (0 = es schneit nicht)
uniform float fegen = 0.0;
uniform float dicht = 1.0;
uniform sampler2D karte : filter_nearest, repeat_disable;
uniform int kart_n = 128;
uniform vec2 mitte = vec2(0.0);
uniform float y0 = 0.0;
uniform float weit = 30.0;
uniform float verweh = 1.0;
uniform float offen = 0.0;
uniform vec3 farbe = vec3(0.95);
uniform int hohl_n = 0;
uniform vec4 hohl_a[16];
uniform vec4 hohl_b[16];
varying float deck;
varying float grau;

vec4 punkt(ivec2 c) {
	return texelFetch(karte, ivec2(c.x & (kart_n - 1), c.y & (kart_n - 1)), 0);
}

void vertex() {
	int art = int(floor(UV2.x));
	float z1 = fract(UV2.x) / 0.99;
	float z2 = UV2.y;
	vec3 k = kasten[art];
	vec3 p = VERTEX * k + weg[art];
	float ph = z1 * 6.2832;
	float f = 0.7 + z2 * 1.1;
	p += wirbel * (0.6 + 0.8 * z2) * vec3(sin(zeit * f + ph) + 0.5 * sin(zeit * f * 2.3 + ph * 3.0),
			0.35 * sin(zeit * f * 1.7 + ph * 2.0), cos(zeit * f * 0.9 + ph * 1.7) + 0.5 * sin(zeit * f * 1.9 + ph));
	vec3 rel = mod(p - auge + k * 0.5, k) - k * 0.5;
	float boden_k = 1.0;
	if (art == 3) {
		rel.y = 0.0;
		vec2 o = (auge.xz + rel.xz) / 0.5;
		ivec2 i = ivec2(floor(o));
		vec2 u = fract(o);
		vec4 q = mix(mix(punkt(i), punkt(i + ivec2(1, 0)), u.x), mix(punkt(i + ivec2(0, 1)), punkt(i + ivec2(1, 1)), u.x), u.y);
		float d = clamp(offen * q.g + verweh * q.b, 0.0, 0.45);
		boden_k = smoothstep(0.03, 0.06, d) * (1.0 - smoothstep(weit - 6.0, weit - 1.0, length(auge.xz + rel.xz - mitte)));
		// Böen: Schwaden statt gleichmässig verteilt
		boden_k *= smoothstep(-0.1, 0.7, sin(dot(p.xz - weg[3].xz, vec2(0.35, 0.9)) + zeit * 0.8) + 0.5 * sin(p.z * 1.7 + zeit * 0.53));
		rel.y = y0 + q.r + d + 0.02 + 0.28 * VERTEX.y * VERTEX.y + 0.03 * sin(zeit * 3.0 * f + ph) - auge.y;
	}
	vec3 a = abs(rel) / (k * 0.5);
	a.y = art == 3 ? 0.0 : a.y;
	float dist = length(rel);
	deck = (1.0 - smoothstep(0.75, 1.0, max(a.x, max(a.y, a.z)))) * smoothstep(0.35, 1.1, dist);
	deck *= art == 0 ? 0.85 : (art == 1 ? 1.0 : (art == 2 ? 0.9 : 0.8 * fegen * boden_k));
	vec3 w = auge + rel;
	for (int i = 0; i < hohl_n; i++) {        // nicht in Häusern
		vec2 r = w.xz - hohl_a[i].xy;
		vec2 q = vec2(r.x * hohl_b[i].x - r.y * hohl_b[i].y, r.x * hohl_b[i].y + r.y * hohl_b[i].x);
		if (abs(q.x) < hohl_a[i].z && abs(q.y) < hohl_a[i].w) {
			deck = 0.0;
		}
	}
	grau = smoothstep(0.02, 0.35, rel.y / max(dist, 0.01));      // gegen den hellen Himmel wirken Flocken grau, vor dem Land weiss
	float r = (art == 0 ? mix(0.008, 0.017, z2) : (art == 1 ? mix(0.018, 0.036, z2) : (art == 2 ? mix(0.032, 0.058, z2) : mix(0.008, 0.02, z2))));
	if ((art < 3 && fract(z1 * 7.13 + z2 * 3.7) >= menge) || deck < 0.01) {
		r = 0.0;
	}
	vec3 rechts = INV_VIEW_MATRIX[0].xyz;
	vec3 hoch = INV_VIEW_MATRIX[1].xyz;
	vec2 b = vec2(dot(bahn, rechts), dot(bahn, hoch));
	b = art == 3 ? b * 6.0 : b;                // vom Wind gezogen
	float bl = length(b);
	vec2 bn = bl > 0.01 ? b / bl : vec2(0.0, 1.0);
	vec2 e = (UV * 2.0 - 1.0) * r;
	e = vec2(bn.y, -bn.x) * e.x + bn * e.y * (1.0 + 0.09 * bl);
	w += rechts * e.x + hoch * e.y;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	ALBEDO = farbe * mix(1.0, 0.74, grau);
	ALPHA = dicht * deck * (1.0 - smoothstep(0.45, 1.0, length(q)));
}
