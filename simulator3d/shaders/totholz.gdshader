// Grafik Schritt 4 «Streuobjekte» (boden_streu.gd): Totholz - verwittertes, silbergraues bis braunes Holz mit Längsfasern,
// helle Schnittflächen (Vertex-Farbe b), Moos oben, dunkler am Boden (Vertex-Farbe r), Schnee oben im Winter.
shader_type spatial;
render_mode cull_back;

uniform sampler2D noise_tex : repeat_enable;
uniform float snow = 0.0;          // season (winter)
uniform float snow_amount = 0.0;   // weather (main.ground_mats)
uniform float wet = 0.0;

varying vec3 lp;
varying vec3 wn;
varying vec3 wp;
varying vec2 vc;

void vertex() {
	lp = VERTEX;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vc = COLOR.rb;
}

void fragment() {
	vec3 n = normalize(wn);
	// fibres along the trunk (local x for lying trunks, y for stumps): noise stretched along the longest axis
	float along = abs(lp.x) > abs(lp.y) ? lp.x : lp.y;
	float around = atan(lp.z, abs(lp.x) > abs(lp.y) ? lp.y : lp.x);
	float fib = texture(noise_tex, vec2(along * 0.25, around * 1.3)).r;
	float fib2 = texture(noise_tex, vec2(along * 1.1, around * 4.0) + 0.3).r;
	float blot = texture(noise_tex, wp.xz * 0.4).r;
	vec3 grey = vec3(0.27, 0.25, 0.22);
	vec3 brown = vec3(0.16, 0.115, 0.075);
	vec3 col = mix(grey, brown, smoothstep(0.35, 0.7, blot));
	col *= 0.7 + 0.45 * fib + 0.25 * (fib2 - 0.5);
	col *= 1.0 - 0.45 * smoothstep(0.6, 0.75, fib2);            // cracks
	// cut ends: light wood with rings
	float rings = sin(length(lp.yz) * 90.0 + fib * 6.0) * 0.5 + 0.5;
	col = mix(col, vec3(0.36, 0.28, 0.18) * (0.75 + 0.3 * rings), vc.y);
	// moss on the top, dark near the ground
	float up = smoothstep(0.5, 0.9, n.y + (blot - 0.5) * 0.6) * (1.0 - snow) * (1.0 - vc.y);
	col = mix(col, vec3(0.07, 0.11, 0.03) * (0.7 + 0.6 * fib2), up * 0.6);
	col *= mix(0.5, 1.0, vc.x);
	float sk = max(snow, snow_amount) * smoothstep(0.4, 0.7, n.y);
	col = mix(col, vec3(0.9, 0.92, 0.95), sk);
	ALBEDO = col * (1.0 - 0.35 * wet);
	ROUGHNESS = mix(0.9, 0.5, wet);
}
