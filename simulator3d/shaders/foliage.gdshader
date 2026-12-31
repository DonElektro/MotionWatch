// Tree crowns that move in the wind.
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/pflanzen_wind.gdshaderinc"
#include "res://shaders/schnee_teile.gdshaderinc"

uniform vec4 color : source_color = vec4(0.18, 0.4, 0.17, 1.0);
uniform float wind = 0.0;      // km/h
uniform sampler2D noise_tex;
// «Jahreszeiten» (jahreszeiten.gd): broad-leaved trees bare in winter (only branches left) and blossoming in spring
uniform float bare = 0.0;       // 0 = full crown, 1 = bare (only twigs)
uniform float blossom = 0.0;    // 0 .. 1: white-pink blossoms between the leaves
uniform float cloud_amt = 0.0;      // 3D-4.x gelaende.gd: cloud shadows (0 = off)
uniform vec2 cloud_off = vec2(0.0);
// F6 (31.10.2026, wind_fx.gd): gusts roll through crowns and bushes in the direction of the wind, leaves flutter.
// gust_amt 0 = only the old sway (switched off); Lite: weak.
uniform float gust_amt = 0.0;
uniform vec2 dir = vec2(0.8, 0.6);
// «Flora und Fauna» Phase 1 (scripts/flora.gd): neu = leaf clumps instead of a smooth ball (colour + normal), darker inside
// and below, every plant a little different; ragged = frayed outline (Normal / Hoch, not Lite: alpha test is dear on the Pi).
// neu = 0: exactly as before.
uniform float neu = 0.0;
uniform float ragged = 0.0;
// Paket 1 (scripts/baeume.gd): the part as a smaller, darker core behind branches and leaf tufts; gone when bare.
// kern = 0: as before.
uniform float kern = 0.0;
uniform float kern_y = 1.0;
uniform float kern_dark = 1.0;
varying float v_hue;

void vertex() {
	if (kern > 0.0) {
		VERTEX *= vec3(kern, kern_y, kern) * (1.0 - bare);
	}
	vec3 wp = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	v_hue = fract(sin(dot(floor(wp.xz * 0.5), vec2(12.9898, 78.233))) * 43758.5453);
	float kb = (1.0 - 0.75 * bare) / 60.0;        // bare twigs hardly sway
	float a = pf_boe(wind) * kb;                   // how strong
	float aw = pf_w() * kb;                        // its beat, summed up
	float st = pflanzen_wind.z;
	float s = sin(1.2 * pf_t() + aw + wp.x * 0.37 + wp.z * 0.21);
	float f = sin(4.3 * pf_t() + wp.z + VERTEX.y * 3.0) * 0.25;
	float up = clamp(VERTEX.y + 1.0, 0.0, 2.0);
	VERTEX.x += (s + f) * a * st * 0.35 * up * (1.0 - 0.5 * gust_amt);
	VERTEX.z += (s * 0.4) * a * st * 0.2 * up * (1.0 - 0.5 * gust_amt);
	if (gust_amt > 0.0) {
		float g = smoothstep(0.3, 0.8, texture(noise_tex, pf_welle(wp.xz, 0.02)).r);
		float lean = (0.3 + 1.1 * g) * a + sin(1.6 * pf_t() + aw + wp.x * 0.5) * 0.25 * a * g;   // pushed downwind, swings back
		vec3 off = vec3(dir.x, 0.0, dir.y) * lean * st * 0.3 * up;
		vec3 wv = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		float leaf = sin(7.0 * pf_t() + 6.0 * aw + wv.x * 9.0 + wv.y * 7.0 + wv.z * 8.0) * 0.022 * min(a * 1.5, 1.2) * pflanzen_wind.w;   // fluttering leaves
		VERTEX += (inverse(mat3(MODEL_MATRIX)) * off + NORMAL * leaf * (0.4 + g)) * gust_amt;
	}
}

void fragment() {
	vec3 w = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float sd = schnee_deckung(CAMERA_VISIBLE_LAYERS);
	float s_up = sd > 0.0 ? (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y : 0.0;   // before the leaf bumps
	float n = texture(noise_tex, w.xz * 0.15 + w.y * 0.1).r;
	vec3 col = color.rgb * (0.65 + 0.6 * n);
	if (bare > 0.0 || blossom > 0.0) {
		float f = texture(noise_tex, w.xz * 1.7 + vec2(w.y * 1.3, w.y * 0.6)).r;   // fine pattern: twigs, blossoms
		if (bare > 0.0) {
			if (f < bare * 0.82) {
				discard;                                     // the crown gets see-through: only a web of branches
			}
			col = mix(col, vec3(0.26, 0.2, 0.15) * (0.7 + 0.5 * n), bare);   // what is left: brown twigs
		}
		if (blossom > 0.0 && f > 1.0 - 0.45 * blossom) {
			col = mix(vec3(0.86, 0.84, 0.82), vec3(0.88, 0.7, 0.76), n);    // apple / cherry blossom
		}
	}
	if (neu > 0.0) {
		vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
		vec3 bw = abs(wn) + 0.05;
		bw /= bw.x + bw.y + bw.z;                                            // three planes: no streaks on the sides
		float c1 = texture(noise_tex, w.yz * 0.9).r * bw.x + texture(noise_tex, w.xz * 0.9).r * bw.y + texture(noise_tex, w.xy * 0.9).r * bw.z;   // leaf clumps (~1 m)
		float c2 = texture(noise_tex, w.yz * 2.6 + 0.3).r * bw.x + texture(noise_tex, w.xz * 2.6 + 0.3).r * bw.y + texture(noise_tex, w.xy * 2.6 + 0.3).r * bw.z;   // smaller ones
		float clump = c1 * 0.6 + c2 * 0.4;
		float gap = smoothstep(0.38, 0.62, clump);
		col *= mix(vec3(0.9, 1.0, 0.92), vec3(1.1, 1.03, 0.85), v_hue);
		col *= mix(0.42, 1.08, gap);                                         // deep gaps between the clumps
		col *= mix(0.62, 1.0, smoothstep(-0.7, 0.45, wn.y));                 // underside in the shade of the crown
		col = mix(col, col * vec3(1.06, 1.12, 0.78), smoothstep(0.55, 0.9, c2) * 0.35 * (1.0 - bare));   // light leaf tips
		// bumpy normal from the clumps (no tangents: screen-space derivative, like maggie_fell.gdshader)
		vec3 sx = dFdx(VERTEX);
		vec3 sy = dFdy(VERTEX);
		float hx = dFdx(clump);
		float hy = dFdy(clump);
		vec3 r1 = cross(sy, NORMAL);
		vec3 r2 = cross(NORMAL, sx);
		float det = dot(sx, r1);
		vec3 grad = sign(det) * (hx * r1 + hy * r2);
		NORMAL = normalize(abs(det) * NORMAL - grad * 0.45);
		if (ragged > 0.0) {
			float rim = 1.0 - abs(dot(normalize(NORMAL), normalize(-VERTEX)));
			if (rim > 0.5 && clump < (rim - 0.45) * 1.25 * ragged) {
				discard;                                                     // frayed outline: leaves, not a ball
			}
		}
		BACKLIGHT = col * 0.1;
	}
	if (kern > 0.0) {
		col *= kern_dark;
	}
	if (sd > 0.0 && s_up > 0.0) {                                            // snow on top, in clumps, leaves look through the frayed edge
		float sk = texture(noise_tex, w.xz * 0.9 + w.y * 0.35).r * 0.55 + texture(noise_tex, w.xz * 3.1 - w.y * 1.3).r * 0.45;
		float sm = smoothstep(0.0, 0.09, s_up * 1.05 + (sk - 0.5) * 1.5 + (texture(noise_tex, w.xz * 0.17 + w.y * 0.23).r - 0.5) * 0.9 * (1.0 - s_up) - mix(1.25, 0.58, sd));
		col = mix(col, vec3(0.84, 0.87, 0.93) * (0.8 + 0.2 * sk), sm * (0.95 - 0.7 * bare));
	}
	ALBEDO = col * (1.0 - cloud_amt * smoothstep(0.52, 0.68, texture(noise_tex, (w.xz + cloud_off) * 0.0035).r));   // gelaende.gd: cloud shadows
	ROUGHNESS = 0.9;
}
