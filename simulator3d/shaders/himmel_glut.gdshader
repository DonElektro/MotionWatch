// «Neuer Himmel» (himmel.gd): Gipfelglühen. Wenn das Tal schon (oder noch) im Schatten liegt, bekommen die hohen Hänge, die zur Sonne
// schauen, das letzte (erste) Licht. Rechnet Ort und Neigung aus der Tiefe des Bildes; nur in der Dämmerung sichtbar, nicht in
// «einfach» / Lite. Ebenen der Helfer und Fotos: die Kameras von MoveEye und das Wärmebild sehen es nie.
shader_type spatial;
render_mode unshaded, blend_add, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;

uniform sampler2D tiefe : hint_depth_texture, filter_nearest;
uniform float gl = 1.0;                   // 1 = OpenGL (Tiefe -1 … 1), 0 = Vulkan (0 … 1)
uniform vec3 farbe : source_color = vec3(1.0, 0.45, 0.5);
uniform float kraft = 0.0;
uniform vec3 sonne_dir = vec3(1.0, 0.0, 0.0);
uniform float unten = 60.0;               // Welt-Höhe: ab hier beginnt das Licht, ab «oben» ist es voll
uniform float oben = 300.0;
uniform float dunst = 0.0007;

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

void fragment() {
	float z = textureLod(tiefe, SCREEN_UV, 0.0).r;
	vec4 vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, gl > 0.5 ? z * 2.0 - 1.0 : z, 1.0);
	vec3 pv = vp.xyz / (abs(vp.w) < 1e-9 ? 1e-9 : vp.w);
	vec3 w = (INV_VIEW_MATRIX * vec4(pv, 1.0)).xyz;
	vec3 n = cross(dFdx(w), dFdy(w));
	float len = length(pv);
	n = normalize(n + vec3(0.0, 1e-9, 0.0));
	n *= dot(n, w - CAMERA_POSITION_WORLD) > 0.0 ? -1.0 : 1.0;                 // zum Auge hin
	float hang = smoothstep(-0.15, 0.75, dot(n, normalize(vec3(sonne_dir.x, 0.12, sonne_dir.z))));
	// weit weg ist die Tiefe zu ungenau für die Neigung: dort leuchtet, was der Sonne gegenüber liegt
	float fern = smoothstep(0.0, 0.9, 0.35 - dot(normalize(w.xz - CAMERA_POSITION_WORLD.xz + vec2(1e-3)), normalize(sonne_dir.xz + vec2(1e-5))));
	hang = mix(hang, fern, smoothstep(450.0, 900.0, len));
	float a = smoothstep(unten, oben, w.y) * hang * exp(-len * dunst) * kraft;
	a *= z > 0.0000008 ? smoothstep(60.0, 200.0, len) : 0.0;                    // nicht auf den Himmel, nicht auf nahe Bäume
	ALBEDO = farbe * a;
	ALPHA = 1.0;
}
