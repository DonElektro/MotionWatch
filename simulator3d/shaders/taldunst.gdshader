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
	// die fernste von 5 Proben nebeneinander (± 3 und ± 7 Bildpunkte): schmale Dinge (einzelne Tannen) liegen so im selben Dunst wie der
	// Hang dahinter - sonst zeichnet jede Tanne einen senkrechten dunklen Strich in den Dunst
	vec2 px = 1.0 / VIEWPORT_SIZE;
	float z = texture(tiefe, SCREEN_UV).r;
	float z1 = texture(tiefe, SCREEN_UV + vec2(px.x * 3.0, 0.0)).r;
	float z2 = texture(tiefe, SCREEN_UV - vec2(px.x * 3.0, 0.0)).r;
	float z3 = texture(tiefe, SCREEN_UV + vec2(px.x * 7.0, 0.0)).r;
	float z4 = texture(tiefe, SCREEN_UV - vec2(px.x * 7.0, 0.0)).r;
	float zf = gl > 0.5 ? max(max(z1, z2), max(z3, z4)) : min(min(z1, z2), min(z3, z4));
	// nur für Dinge, die schon weit weg sind (nah bleibt die Kante scharf: kein Dunst-Saum um nahe Pfosten)
	float nahz = gl > 0.5 ? step(z, 0.9990) : step(0.0006, z);
	z = mix(gl > 0.5 ? max(z, zf) : min(z, zf), z, nahz);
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
	vec2 q = CAMERA_POSITION_WORLD.xz + normalize(dir.xz + vec2(1e-5)) * 700.0;   // (nach der Richtung, nicht nach der Tiefe: keine Streifen an Kanten)
	float n = texture(noise_tex, (q + weg) * 0.0009).r * 0.7 + texture(noise_tex, (q + weg * 1.6) * 0.0031).r * 0.3;
	float a = 1.0 - exp(-e * dichte * (0.45 + 1.1 * n));
	float g = pow(max(dot(dir, sonne_dir), 0.0), 6.0);
	ALBEDO = farbe + sonne * (0.12 + g);
	ALPHA = clamp(a, 0.0, 0.93);
}
