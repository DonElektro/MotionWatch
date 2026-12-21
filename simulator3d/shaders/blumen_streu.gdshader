// Grafik Schritt 4 «Streuobjekte» (boden_streu.gd): Büschel aus Alpenblumen - Vertex-Farbe (sRGB), Alpha = Höhe über dem
// Boden (die Blüten wiegen im Wind, der Fuss steht still). Beidseitig (dünne Stängel, Blütenblätter).
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D noise_tex : repeat_enable;
uniform float wind = 3.0;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float h = COLOR.a;
	float s = sin(TIME * (1.6 + 0.04 * wind) + w.x * 0.7 + w.z * 0.5) * (0.02 + 0.004 * wind) * h * 4.0;
	VERTEX.x += s;
	VERTEX.z += s * 0.6;
}

void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(2.2));
	ALBEDO = c;
	ROUGHNESS = 0.75;
}
