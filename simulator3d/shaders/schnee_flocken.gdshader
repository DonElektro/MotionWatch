// Schneeflocken im Fenster (Nr. haeuser-3, Punkt 2; scripts/schnee.gd): ein Netz aus Vierecken, die Grafikkarte bewegt sie.
// Drei Grössen in drei umlaufenden Kästen um die Kamera: nah gross und weich, Mitte normal, fern fein.
// VERTEX = Zufall 0 … 1 (Ort), UV = Ecke, UV2 = (Grösse 0 / 1 / 2 + Zufall · 0,99, Zufall)
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;

uniform vec3 weg[3];                         // aufsummierter Weg je Kasten (Wind und Fall), schon umlaufend
uniform vec3 kasten[3];
uniform vec3 auge = vec3(0.0);
uniform vec3 bahn = vec3(0.0, -1.0, 0.0);    // Richtung und Tempo: kleine Streckung
uniform float zeit = 0.0;
uniform float wirbel = 0.2;
uniform float menge = 1.0;
uniform vec3 farbe = vec3(0.95);
uniform int hohl_n = 0;
uniform vec4 hohl_a[16];
uniform vec4 hohl_b[16];
varying float deck;
varying float grau;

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
	vec3 a = abs(rel) / (k * 0.5);
	float d = length(rel);
	deck = (1.0 - smoothstep(0.75, 1.0, max(a.x, max(a.y, a.z)))) * smoothstep(0.35, 1.1, d);
	deck *= art == 0 ? 0.85 : (art == 1 ? 1.0 : 0.9);
	vec3 w = auge + rel;
	for (int i = 0; i < hohl_n; i++) {        // nicht in Häusern
		vec2 r = w.xz - hohl_a[i].xy;
		vec2 q = vec2(r.x * hohl_b[i].x - r.y * hohl_b[i].y, r.x * hohl_b[i].y + r.y * hohl_b[i].x);
		if (abs(q.x) < hohl_a[i].z && abs(q.y) < hohl_a[i].w) {
			deck = 0.0;
		}
	}
	grau = smoothstep(0.02, 0.35, rel.y / max(d, 0.01));      // gegen den hellen Himmel wirken Flocken grau, vor dem Land weiss
	float r = (art == 0 ? mix(0.010, 0.022, z2) : (art == 1 ? mix(0.018, 0.036, z2) : mix(0.032, 0.058, z2)));
	if (fract(z1 * 7.13 + z2 * 3.7) > menge || deck < 0.01) {
		r = 0.0;
	}
	vec3 rechts = INV_VIEW_MATRIX[0].xyz;
	vec3 hoch = INV_VIEW_MATRIX[1].xyz;
	vec2 b = vec2(dot(bahn, rechts), dot(bahn, hoch));
	float bl = length(b);
	vec2 bn = bl > 0.01 ? b / bl : vec2(0.0, 1.0);
	vec2 e = (UV * 2.0 - 1.0) * r;
	e = vec2(bn.y, -bn.x) * e.x + bn * e.y * (1.0 + 0.09 * bl);
	w += rechts * e.x + hoch * e.y;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	ALBEDO = farbe * mix(1.0, 0.55, grau);
	ALPHA = deck * (1.0 - smoothstep(0.45, 1.0, length(q)));
}
