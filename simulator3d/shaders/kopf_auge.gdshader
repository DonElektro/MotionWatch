shader_type spatial;
// Augen der Spielfigur (figur_kopf.gd): Lederhaut + Iris aus einem Bild, Blick = Verschiebung, Schatten der Lider in COLOR.rgb,
// COLOR.a 1 = linkes Auge. Nass: kleiner scharfer Glanz.
render_mode cull_back;
uniform sampler2D bild : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 iris : source_color = vec3(0.35, 0.28, 0.2);
uniform vec2 blick = vec2(0.0);                       // x: nach links der Figur, y: nach oben
varying vec3 schatten;

void fragment() {
	vec2 p = (UV - 0.5) * 2.0 - vec2(blick.x, -blick.y);
	vec4 b = texture(bild, clamp(p * 0.5 + 0.5, 0.004, 0.996));
	vec3 farbig = b.rgb * iris * 1.45;
	float r = length(p) / 0.425;
	farbig = mix(farbig, b.rgb * mix(iris, vec3(0.55, 0.38, 0.18), 0.45) * 1.4, smoothstep(0.62, 0.42, r) * 0.6);     // wärmer um die Pupille
	schatten = pow(COLOR.rgb, vec3(0.8, 1.0, 1.05));
	ALBEDO = mix(b.rgb, farbig, b.a) * schatten;
	ROUGHNESS = 0.06;
	SPECULAR = 0.55 * schatten.g;
	METALLIC = 0.0;
}

void light() {
	float nl = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += clamp((nl + 0.15) / 1.15, 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(VIEW + LIGHT);
	float s = pow(clamp(dot(NORMAL, h), 0.0, 1.0), 900.0) * 1.6 + pow(clamp(dot(NORMAL, h), 0.0, 1.0), 90.0) * 0.05;
	SPECULAR_LIGHT += s * schatten.g * smoothstep(0.0, 0.2, nl) * mix(0.35, 1.0, ATTENUATION) * LIGHT_COLOR;
}
