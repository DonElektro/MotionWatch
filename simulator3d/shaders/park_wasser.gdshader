// Park-Dinge (Nr. haeuser-3, Punkt 7): Wasser im Brunnen und der Strahl aus der Röhre. UV2.x = 0 Fläche im Trog, 1 fallender Strahl.
// UV in Metern (Strahl: v = Weg seit der Röhre). COLOR.a = Deckung. TIME läuft nur als Verschiebung, nichts springt.
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

uniform vec4 farbe : source_color = vec4(0.16, 0.36, 0.42, 1.0);

varying float strahl;

float zuf(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float rau(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(zuf(i), zuf(i + vec2(1.0, 0.0)), f.x), mix(zuf(i + vec2(0.0, 1.0)), zuf(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	strahl = UV2.x;
}

void fragment() {
	float t = mod(TIME, 600.0);
	if (strahl > 0.5) {
		float s = rau(vec2(UV.x * 90.0, UV.y * 9.0 - t * 13.0));
		ALBEDO = mix(vec3(0.60, 0.74, 0.80), vec3(0.95, 0.98, 1.0), s);
		ALPHA = clamp(COLOR.a * (0.55 + 0.5 * s), 0.0, 1.0);
		ROUGHNESS = 0.12;
		SPECULAR = 0.7;
	} else {
		float a = rau(UV * 7.0 + vec2(t * 0.35, t * 0.22)) + rau(UV * 11.0 - vec2(t * 0.28, t * 0.41));
		float b = rau(UV * 7.0 + vec2(t * 0.35 + 0.35, t * 0.22)) + rau(UV * 11.0 - vec2(t * 0.28 - 0.35, t * 0.41));
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((a - b) * 0.22, 0.0, (a - 1.0) * 0.10, 0.0)).xyz);
		ALBEDO = farbe.rgb * (0.8 + 0.25 * a) + vec3(0.10) * smoothstep(1.45, 1.8, a);
		ALPHA = COLOR.a;
		ROUGHNESS = 0.08;
		SPECULAR = 0.8;
	}
}
