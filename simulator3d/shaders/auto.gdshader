// Fahrzeuge (Nr. haeuser-3, Punkt 4): EINE Oberfläche für Lack, Gummi, Chrom, Stoff und Kunststoff, damit ein Fahrzeug ein Zeichenaufruf
// bleibt (dazu einer für die Scheiben). COLOR = Farbe, UV.x = Rauheit, UV.y = Metall, UV2.x = 1 Lack (spiegelt am Rand den Himmel),
// 2 innen (kein Schnee, keine Nässe). Rückseiten zeigen die helle Innenverkleidung: so braucht die Karosserie nur eine Haut.
shader_type spatial;
render_mode cull_disabled;

uniform float schnee = 0.0;
uniform float nass = 0.0;
uniform vec3 innen : source_color = vec3(0.56, 0.55, 0.53);
varying vec3 weltn;

void vertex() {
	weltn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 c = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));      // opengl3 rechnet direkt in sRGB
	float r = UV.x;
	float met = UV.y;
	bool lack = UV2.x > 0.5 && UV2.x < 1.5;
	bool drin = UV2.x > 1.5 || !FRONT_FACING;
	float spez = lack ? 0.6 : 0.4;
	if (!FRONT_FACING) {
		c = lack ? innen : c * 0.5;
		r = 0.95;
		met = 0.0;
		spez = 0.2;
	}
	if (!drin) {
		c = mix(c, vec3(0.86, 0.90, 0.96), schnee * smoothstep(0.45, 0.75, weltn.y));
		r = mix(r, r * 0.5, nass);
	}
	ALBEDO = c;
	ROUGHNESS = r;
	METALLIC = met;
	SPECULAR = spez;
}
