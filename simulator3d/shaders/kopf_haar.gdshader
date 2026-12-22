shader_type spatial;
// Haare der Spielfigur aus Strähnen (figur_kopf.gd): Glanz entlang des Haares (zwei Bänder), innen dunkler.
// COLOR.r = Tiefe (0 innen), COLOR.g = Zufall je Strähne, COLOR.b = Weg von der Wurzel zur Spitze.
render_mode cull_disabled, depth_draw_opaque;
uniform vec3 farbe : source_color = vec3(0.3, 0.2, 0.1);
uniform sampler2D bild : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float schnitt = 0.32;
varying vec3 lauf;
varying vec3 aussen;
varying float hell;
varying float tief;

void vertex() {
	aussen = MODELVIEW_NORMAL_MATRIX * NORMAL;
	lauf = MODELVIEW_NORMAL_MATRIX * TANGENT;             // Richtung des Haares (glatt über die ganze Strähne)
}

void fragment() {
	vec4 b = texture(bild, UV);
	vec2 px = max(abs(dFdx(UV)), abs(dFdy(UV))) * vec2(textureSize(bild, 0));
	float stufe = max(0.0, log2(max(px.x, px.y)));
	float a = b.a * (1.0 + stufe * 0.28);                 // weiter weg: das Haar wird nicht dünner
	if (a < schnitt) discard;
	hell = b.r;
	tief = COLOR.r;
	float z = COLOR.g;
	vec3 c = farbe * mix(0.55, 1.45, b.r) * mix(0.9, 1.12, z);
	c = mix(c, c * vec3(1.14, 1.05, 0.93), smoothstep(0.5, 1.0, COLOR.b) * 0.7);      // Spitzen etwas heller
	ALBEDO = c * COLOR.r * 0.74;
	ROUGHNESS = 0.62;
	SPECULAR = 0.15;
	NORMAL = normalize(aussen);                            // beide Seiten der Strähne wie die Aussenseite des Haars
}

void light() {
	vec3 t0 = normalize(lauf);
	float nl = dot(NORMAL, LIGHT);
	float d = clamp((nl + 0.35) / 1.35, 0.0, 1.0);
	float tl = dot(t0, LIGHT);
	DIFFUSE_LIGHT += d * mix(1.0, sqrt(max(0.0, 1.0 - tl * tl)), 0.45) * 0.82 * ATTENUATION * LIGHT_COLOR / PI;
	vec3 h = normalize(LIGHT + VIEW);
	vec3 t1 = normalize(t0 + NORMAL * (0.10 + (hell - 0.5) * 0.35));
	vec3 t2 = normalize(t0 + NORMAL * (-0.18 + (hell - 0.5) * 0.35));
	float s1 = sqrt(max(0.0, 1.0 - pow(dot(t1, h), 2.0))), s2 = sqrt(max(0.0, 1.0 - pow(dot(t2, h), 2.0)));
	float an = smoothstep(-0.2, 0.5, nl);
	vec3 sp = vec3(0.007) * pow(s1, 120.0) + (farbe * 0.32 + 0.0015) * pow(s2, 26.0) * hell;
	SPECULAR_LIGHT += sp * an * ATTENUATION * LIGHT_COLOR * tief;
}
