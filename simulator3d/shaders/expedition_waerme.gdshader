// Expedition: das Wärmebild am Roboter. Liest den 14-Bit-Code von thermal_inc.gdshaderinc (rot = obere, grün = untere 7 Bit) und
// zeigt ihn in Farben: kalt dunkelblau, warm orange bis weiss.
shader_type canvas_item;
uniform float kalt = 0.0;
uniform float warm = 34.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float hi = clamp(floor(c.r * 255.0 + 0.5) - 128.0, 0.0, 127.0);
	float lo = clamp(floor(c.g * 255.0 + 0.5) - 128.0, 0.0, 127.0);
	float t = (hi * 128.0 + lo) / 16383.0 * 440.0 - 40.0;
	float f = clamp((t - kalt) / (warm - kalt), 0.0, 1.0);
	vec3 a = mix(vec3(0.02, 0.02, 0.12), vec3(0.36, 0.05, 0.45), smoothstep(0.0, 0.35, f));
	a = mix(a, vec3(0.95, 0.42, 0.08), smoothstep(0.35, 0.68, f));
	a = mix(a, vec3(1.0, 0.95, 0.72), smoothstep(0.68, 1.0, f));
	COLOR = vec4(a, 1.0);
}
