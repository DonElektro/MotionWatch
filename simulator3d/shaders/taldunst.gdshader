// Dunst über dem Bergtal (grafik_natur.gd, «6 Himmel», nicht Lite): eine Fläche vor der grossen Ansicht, die aus der Tiefe des
// Bildes rechnet, wie viel Dunst zwischen Auge und Landschaft liegt. Die Dichte nimmt mit der Höhe ab (Skala hoehe), nahe Dinge
// bleiben klar. Liegt auf der Ebene der Helfer (main.HELPER_LAYER): die Kameras von MoveEye und das Wärmebild sehen sie nie.
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform sampler2D tiefe : hint_depth_texture, filter_nearest;
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform float dichte = 0.0;                              // am Talboden, pro m
uniform float boden_y = 0.0;                             // Welt-Höhe des Talbodens
uniform float hoehe = 70.0;                              // in so viel Metern nimmt der Dunst auf ein Drittel ab
uniform vec3 farbe : source_color = vec3(0.7, 0.78, 0.88);
uniform vec3 sonne : source_color = vec3(0.0);           // Farbe im Gegenlicht
uniform vec3 sonne_dir = vec3(0.0, 1.0, 0.0);
uniform vec2 weg = vec2(0.0);
uniform float gl = 1.0;                                  // 1 = OpenGL (Tiefe -1 … 1), 0 = Vulkan (0 … 1)

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

void fragment() {
	float z = texture(tiefe, SCREEN_UV).r;
	vec3 ndc = vec3(SCREEN_UV * 2.0 - 1.0, gl > 0.5 ? z * 2.0 - 1.0 : z);
	vec4 vp = INV_PROJECTION_MATRIX * vec4(ndc, 1.0);
	vec3 pv = vp.xyz / (abs(vp.w) < 1e-9 ? 1e-9 : vp.w);   // (unter Vulkan ist w negativ: nie mit max() kappen, sonst «alles weit weg»)
	float len = min(length(pv), 5000.0);
	vec3 dir = normalize((INV_VIEW_MATRIX * vec4(normalize(pv), 0.0)).xyz);
	float h0 = max(CAMERA_POSITION_WORLD.y - boden_y, 0.0);
	float l = max(len - 40.0, 0.0);                        // die nächsten 40 m bleiben klar
	// genaues Integral der Dichte exp(-h / hoehe) entlang des Blicks
	float k = dir.y / hoehe;
	float e = abs(k * l) < 1e-3 ? l : (1.0 - exp(clamp(-k * l, -20.0, 20.0))) / k;
	e = min(e * exp(-h0 / hoehe), l * 1.5);
	// Schwaden: am Ziel im Tal etwas ungleich, ziehen langsam
	// Schwaden: nur ganz grob und weich. (Ursache der senkrechten Streifen, Runde 3: das Rauschen hing nur von der Blick-
	// richtung ab, also senkrecht gleich; feines Rauschen am echten Ort zeichnet dafür jede Tiefenkante nach)
	vec2 q = CAMERA_POSITION_WORLD.xz + dir.xz * min(len, 1400.0);
	float n = textureLod(noise_tex, (q + weg) * 0.00045, 3.0).r;
	float a = 1.0 - exp(-e * dichte * (0.7 + 0.6 * n));
	float g = pow(max(dot(dir, sonne_dir), 0.0), 6.0);
	ALBEDO = farbe + sonne * (0.12 + g);
	ALPHA = clamp(a, 0.0, 0.93);
}
