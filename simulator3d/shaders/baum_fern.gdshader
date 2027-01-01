// «Flora und Fauna» Paket 1 (scripts/baeume.gd): a tree far away = a picture that turns to the camera.
// imp = 0 (old, flat): one picture texturen/flora_fern_<art>.png turning round the upright axis.
// Grafik «Bäume fern» (21.12.2026), imp = 1: a 3D picture (impostor) - the tree photographed from na directions round it and
// ne heights (werkzeuge/baum_impostor.gd -> texturen/baum_imp_<art>.webp + baum_imp_<art>_n.webp); the shader takes the
// two nearest directions and heights and blends them, so the tree turns with you instead of being a flat board, and lights
// it with the baked normals (sun side bright, shadow side dark).
// Picture: R = brightness of the leaves (to the colour of the crown, /2), G = 1 leaves in front, B = brightness of the bark (/2),
// A = cover. Normal picture: normal in the frame (x right, y up, z to the camera) * 0.5 + 0.5.
// Winter (22.12.2026): 8 broad-leaved species have a second pair of pictures of the bare tree (baum_imp_<art>_kahl[_n].webp, same
// frames): when leaves fall, each pixel changes from the summer to the bare picture (noise < bare): 0 = only summer, 1 = only bare.
// INSTANCE_CUSTOM.xyz = from the foot to the centre of the crown (near / far switch like the cards), .w = crown material index.
// Instance: rotation round y (direction of the tree) and scale (x = size, y = height factor; negative x = mirrored, imp = 0).
shader_type spatial;
// shadows_disabled (22.12.2026): the picture stands in the middle of its own shadow caster (cone / ball) - it would be black
// between the near / far switch and the end of the shadows; the shading comes from the baked normals.
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;
#include "res://shaders/pflanzen_wind.gdshaderinc"
#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D imp_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D imp_nrm : filter_linear_mipmap, repeat_disable;
uniform sampler2D imp_kahl : filter_linear_mipmap, repeat_disable;     // bare tree (set by baeume.gd only while it is needed)
uniform sampler2D imp_kahl_n : filter_linear_mipmap, repeat_disable;
uniform float kahl_da = 0.0;         // 1 = this species has the bare pictures
uniform sampler2D noise_tex;
uniform vec4 cols[16] : source_color;
uniform vec4 states[16];
uniform vec4 bark_col : source_color = vec4(0.4, 0.3, 0.2, 0.0);
uniform vec2 size = vec2(5.0, 7.0);
uniform float near_d = 45.0;
uniform float fade_band = 0.0;
uniform float wind = 0.0;
uniform float cloud_amt = 0.0;
uniform vec2 cloud_off = vec2(0.0);
uniform float imp = 0.0;
uniform float na = 8.0;              // directions round the tree
uniform float ne = 2.0;              // heights (0°, elev, 2 elev …)
uniform float elev = 40.0;           // degrees between the heights
uniform float mid = 3.5;             // centre of the frames above the foot (m, at scale 1)
uniform float px_h = 192.0;          // pixels of one frame (height) - for the alpha test in the small mipmaps
uniform float schnee = 0.0;
uniform float leaf_k = 2.1;
uniform float einfach = 0.0;         // Lite: the nearest frame only (one texture read), no normal picture, upright when close

varying vec3 wpos;
varying vec3 v_col;
varying float v_bare;
varying float v_bl;
varying vec3 v_n;
varying vec3 v_r;
varying vec3 v_u;
varying vec3 v_v;
varying vec2 v_fr;                   // frame position: direction (0..na), height (0..ne-1)
varying float v_fade;
varying float v_hue;
varying float f_dir;                 // direct light: back to the baked shade (the sky light gets the lift)

void vertex() {
	vec3 foot = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float sx = length(MODEL_MATRIX[0].xyz);
	float flip = sign(dot(MODEL_MATRIX[0].xyz, vec3(1.0, 0.0, 0.0)) + 1e-4);
	float sy = length(MODEL_MATRIX[1].xyz);
	int k = clamp(int(INSTANCE_CUSTOM.w + 0.5), 0, 15);
	v_col = cols[k].rgb;
	v_bare = states[k].x;
	v_bl = states[k].y;
	vec3 cw = foot + INSTANCE_CUSTOM.xyz;
	v_hue = fract(sin(dot((imp > 0.5 ? cw : foot).xz, vec2(12.9898, 78.233))) * 43758.5453);   // 3D picture: the same green as the near tree
	float dcam = length(cw - CAMERA_POSITION_WORLD);
	// Round 2: with a band the picture is there in full from its beginning; the near tree in front of it thins out (dithered)
	// - through its holes you see the picture, not the sky: no visible raster at the switch
	v_fade = fade_band > 0.0 ? step(near_d - fade_band, dcam) : step(near_d, dcam);
	float a = pf_boe(wind) / 60.0 * pflanzen_wind.z;
	float aw = pf_w() / 60.0;
	vec3 w;
	if (imp > 0.5) {
		vec3 ctr = foot + vec3(0.0, mid * sy, 0.0);
		vec3 tc = CAMERA_POSITION_WORLD - ctr;
		float dl = max(length(tc), 0.01);
		vec3 v = tc / dl;
		if (einfach > 0.5) {
			v = normalize(vec3(v.x, v.y * smoothstep(8.0, 30.0, dl), v.z));    // close: upright (no card leaning over you)
		}
		vec3 hz = vec3(v.x, 0.0, v.z);
		vec3 right = length(hz) > 0.001 ? normalize(cross(vec3(0.0, 1.0, 0.0), hz)) : vec3(1.0, 0.0, 0.0);
		vec3 upv = normalize(cross(v, right));
		float sway = sin(1.2 * pf_t() + aw + foot.x * 0.37 + foot.z * 0.21) * a * 0.35 * VERTEX.y * VERTEX.y;
		w = ctr + right * (VERTEX.x * size.x * sx + sway) + upv * ((VERTEX.y - 0.5) * size.y * sy);
		// which frames: direction round the tree in its own space, height of the camera
		float yaw = atan(-MODEL_MATRIX[0].z, MODEL_MATRIX[0].x);
		float az = atan(v.x, v.z) - yaw;
		float fa = mod(az / 6.2831853 * na, na);
		float el = degrees(asin(clamp(v.y, -1.0, 1.0)));
		v_fr = vec2(fa, clamp(el / elev, 0.0, ne - 1.0));
		v_r = right;
		v_u = upv;
		v_v = v;
	} else {
		vec3 to_cam = CAMERA_POSITION_WORLD - foot;
		to_cam.y = 0.0;
		to_cam = length(to_cam) > 0.01 ? normalize(to_cam) : vec3(0.0, 0.0, 1.0);
		vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), to_cam));
		float sway = sin(1.2 * pf_t() + aw + foot.x * 0.37 + foot.z * 0.21) * a * 0.5 * VERTEX.y * VERTEX.y;
		w = foot + right * (VERTEX.x * size.x * sx * flip) + vec3(0.0, VERTEX.y * size.y * sy, 0.0) + right * sway;
		v_n = normalize(to_cam + right * VERTEX.x * 1.4 + vec3(0.0, 0.25, 0.0));
		v_r = right;
		v_u = vec3(0.0, 1.0, 0.0);
		v_v = to_cam;
		v_fr = vec2(0.0);
	}
	if (v_fade <= 0.0) {
		w = foot;                                   // near: the real tree
	}
	wpos = w;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}

float dither(vec2 p) {
	return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715))));
}

vec2 fuv(vec2 uv, float i, float r) {
	return (vec2(mod(i, na), r) + clamp(uv, vec2(0.002), vec2(0.998))) / vec2(na, ne);
}

vec4 rahmen(sampler2D tx, vec2 uv, float i0, float r0, float r1, float wa, float we) {
	return mix(mix(texture(tx, fuv(uv, i0, r0)), texture(tx, fuv(uv, i0 + 1.0, r0)), wa),
			mix(texture(tx, fuv(uv, i0, r1)), texture(tx, fuv(uv, i0 + 1.0, r1)), wa), we);
}

void fragment() {
	if (v_fade < 1.0 && dither(FRAGCOORD.xy) >= v_fade) {
		discard;                                    // cross-fade: the near tree still has these pixels
	}
	vec4 t;
	vec3 nf = vec3(0.0, 0.0, 1.0);
	if (imp > 0.5) {
		float i0 = floor(v_fr.x);
		float wa = v_fr.x - i0;
		float r0 = floor(v_fr.y);
		float we = v_fr.y - r0;
		float r1 = min(r0 + 1.0, ne - 1.0);
		vec2 uv = vec2(UV.x, UV.y);
		if (einfach > 0.5) {
			t = texture(imp_tex, fuv(uv, floor(v_fr.x + 0.5), floor(v_fr.y + 0.5)));
			nf = normalize(vec3((UV.x - 0.5) * 1.5, 0.35, 0.8));
		} else {
		// (v_bare is the same all over a tree: the two ifs never split a tree, so the mipmaps stay right)
		if (kahl_da < 0.5 || v_bare < 0.995) {
			t = rahmen(imp_tex, uv, i0, r0, r1, wa, we);
			nf = rahmen(imp_nrm, uv, i0, r0, r1, wa, we).xyz * 2.0 - 1.0;
		}
		if (kahl_da > 0.5 && v_bare > 0.005) {
			vec4 tk = rahmen(imp_kahl, uv, i0, r0, r1, wa, we);
			vec3 nk = rahmen(imp_kahl_n, uv, i0, r0, r1, wa, we).xyz * 2.0 - 1.0;
			if (v_bare >= 0.995 || texture(noise_tex, UV * vec2(3.0, 5.0) + wpos.xz * 0.05).r < v_bare * 1.02) {
				t = tk;
				nf = nk;
			}
		}
		}
		vec2 ts = UV * vec2(px_h * size.x / max(size.y, 0.01), px_h);
		float lodv = log2(max(max(length(dFdx(ts)), length(dFdy(ts))), 1.0));
		if (t.a < mix(0.45, 0.25, clamp(lodv / 3.0, 0.0, 1.0))) {
			discard;
		}
		t.g = step(0.5, t.g);
	} else {
		t = texture(imp_tex, UV);
		if (t.a < 0.42) {
			discard;
		}
	}
	vec3 col;
	float leaf = step(0.5, t.g);
	if (leaf > 0.5 && v_bare > 0.0 && texture(noise_tex, UV * vec2(3.0, 5.0) + wpos.xz * 0.05).r < v_bare * 1.02) {
		leaf = 0.0;                                 // autumn / winter: the leaves go, the bark behind them shows
		if (t.b < 0.04) {
			discard;
		}
	}
	if (leaf > 0.5) {
		col = v_col * t.r * leaf_k;
		if (v_bl > 0.0 && texture(noise_tex, UV * 9.0 + wpos.xz * 0.1).r > 1.0 - 0.45 * v_bl) {
			col = vec3(0.86, 0.8, 0.8) * t.r * 1.6;
		}
		col *= imp > 0.5 ? mix(vec3(0.86, 0.9, 0.9), vec3(1.14, 1.1, 0.88), v_hue) : mix(vec3(0.95, 1.0, 0.94), vec3(1.05, 1.02, 0.9), v_hue);
	} else {
		col = bark_col.rgb * max(t.b, 0.2) * (imp > 0.5 ? 1.45 : 1.8);
	}
	vec3 nw;
	if (imp > 0.5) {
		nw = normalize(v_r * nf.x + v_u * nf.y + v_v * max(nf.z, 0.05));
	} else {
		nw = v_n;
	}
	float sl = max(schnee, schnee_deckung(CAMERA_VISIBLE_LAYERS));      // Bergtal winter, or snow only in the window
	if (sl > 0.0) {
		// (3D picture: the baked normals point well upwards everywhere - snow in patches like on the near tree, not all white)
		float sn = imp > 0.5 ? smoothstep(0.28, 0.62, nf.y * 0.55 + t.r * 0.5) * 0.8 * leaf   // on the lit upper sides of the sprays, soft
				: smoothstep(0.2, 0.6, nw.y);
		col = mix(col, vec3(0.86, 0.88, 0.92), sl * sn);
	}
	col *= 1.0 - cloud_amt * smoothstep(0.52, 0.68, texture(noise_tex, (wpos.xz + cloud_off) * 0.0035).r);
	// Round 2: the baked shade of the crown dims the direct light in full, the light of the sky less (dusk: not black)
	float lift = imp > 0.5 ? mix(1.0, clamp(0.5 / max(t.r, 0.12), 1.0, 2.4), 0.55) * 1.2 : 1.0;
	f_dir = 1.0 / lift;
	col *= lift;
	ALBEDO = col;
	NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	BACKLIGHT = col * (imp > 0.5 ? 0.18 : 0.1) * leaf;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += (vec3(max(ndl, 0.0)) + BACKLIGHT * max(-ndl, 0.0)) * f_dir * ATTENUATION * LIGHT_COLOR / PI;
}
