// Fahrzeuge (Nr. haeuser-3, Punkt 4): EINE Oberfläche für Lack, Gummi, Chrom, Stoff und Kunststoff, damit ein Fahrzeug ein Zeichenaufruf
// bleibt (dazu einer für die Scheiben). COLOR = Farbe, UV.x = Rauheit, UV.y = Metall, UV2.x = 1 Lack, 2 innen (wird nicht
// nass), UV2.y = Anteil Lackfarbe (uniform lack): ein Netz für alle Farben. Schnee liegt als zweite Schicht darüber (auto_einbau.gd). Rückseiten zeigen die helle Innenverkleidung: so braucht die Karosserie nur eine Haut.
shader_type spatial;
render_mode cull_disabled;

uniform vec3 lack : source_color = vec3(0.6, 0.1, 0.1);
uniform float nass = 0.0;
uniform vec3 innen : source_color = vec3(0.56, 0.55, 0.53);

void fragment() {
	vec3 c = OUTPUT_IS_SRGB ? COLOR.rgb : pow(COLOR.rgb, vec3(2.2));      // opengl3 rechnet direkt in sRGB
	if (UV2.y > 0.0) {
		c = lack * (OUTPUT_IS_SRGB ? UV2.y : pow(UV2.y, 2.2));
	}
	float r = UV.x;
	float met = UV.y;
	bool blech = UV2.x > 0.5 && UV2.x < 1.5;
	bool drin = UV2.x > 1.5 || !FRONT_FACING;
	float spez = blech ? 0.6 : 0.4;
	if (!FRONT_FACING) {
		c = blech ? innen : c * 0.5;
		r = 0.95;
		met = 0.0;
		spez = 0.2;
	}
	if (!drin) {
		r = mix(r, r * 0.5, nass);
	}
	ALBEDO = c;
	ROUGHNESS = r;
	METALLIC = met;
	SPECULAR = spez;
}
