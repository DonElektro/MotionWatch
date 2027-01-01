// «Flora und Fauna» Paket 1 (scripts/baeume.gd): tufts of leaf / needle cards at the ends of the branches. Alpha test.
// INSTANCE_CUSTOM.xyz = from the card to the centre of the crown (the same for the whole tree: same sway as the bark, same
// near / far switch), .w = height in the crown part + 1 (0..2) + 4 * index of the crown material (cols / states).
// Drawn image (foto = 0): R = brightness, G = 1 leaf / 0 twig, B = 1 flower / berry, A = cover.
// Grafik «Bäume nah» (21.12.2026): foto = 1 -> foto_tex = photo twig (texturen/baum_<art>.webp, sRGB colour + cover, from
// werkzeuge/baum_fototexturen.py); recoloured by crown colour / season with foto_ref (its mean leaf colour); red-dominant
// pixels (twigs, berries, flowers) keep their own colour. Branch sway (baum_wind.gdshaderinc, the same as the bark), and a
// dithered cross-fade with the far picture (fade_band m before near_d) instead of a hard switch.
// netz = 1: whole trees as one mesh (Bergtal, baeume.gd _netz): CUSTOM0 = centre of the crown + height, CUSTOM1 = centre of the
// card (space of the tree), INSTANCE_CUSTOM.x = index of the crown material.
// Season per crown material: states[k].x bare, .y blossom. schnee: snow on the upper side (Bergtal winter).
shader_type spatial;
render_mode cull_disabled, depth_draw_opaque;

#include "res://shaders/pflanzen_wind.gdshaderinc"
#include "res://shaders/schnee_teile.gdshaderinc"
#include "res://shaders/baum_wind.gdshaderinc"

uniform sampler2D leaf_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D foto_tex : source_color, filter_linear_mipmap, repeat_disable;
uniform float foto = 0.0;
uniform vec4 foto_ref : source_color = vec4(0.35, 0.4, 0.19, 1.0);   // sRGB like cols: the same colour space in every renderer
uniform float foto_gain = 0.8;
uniform sampler2D noise_tex;
uniform vec4 cols[16] : source_color;
uniform vec4 states[16];
uniform vec4 twig_col : source_color = vec4(0.35, 0.27, 0.2, 0.0);
uniform float conifer = 0.0;
uniform float wind = 0.0;
uniform float gust_amt = 0.0;
uniform vec2 dir = vec2(0.8, 0.6);
uniform float cloud_amt = 0.0;
uniform vec2 cloud_off = vec2(0.0);
uniform float near_d = 45.0;
uniform float fade_band = 0.0;
uniform float backlight_k = 0.15;
uniform vec4 bluete_col : source_color = vec4(0.8, 0.8, 0.8, 1.0);   // image B = 1: flowers / berries (alpine rose, elder)
uniform float bluete_an = 1.0;
uniform float schnee = 0.0;
uniform float netz = 0.0;
uniform float bake_normal = 0.0;     // werkzeuge/baum_impostor.gd: write the normal (world) as emission
uniform float bake_occ = 0.0;        // werkzeuge/baum_impostor.gd: all the shade of the crown in the colour (only ambient light there)

varying vec3 wpos;
varying vec3 outn;
varying float hue;
varying vec3 v_col;
varying float v_bl;
varying float v_fade;
varying float v_ao;
varying float v_drop;
varying vec3 v_mitte;                // centre of the crown part (snow: where in the crown, not how the card is turned)
varying float f_dir;                 // fragment -> light: how much of the direct light gets through (shade inside the crown)

void vertex() {
	bool nz = netz > 0.5;
	vec3 cardw = (MODEL_MATRIX * vec4(nz ? CUSTOM1.xyz : vec3(0.0), 1.0)).xyz;
	vec3 cw = nz ? (MODEL_MATRIX * vec4(CUSTOM0.xyz, 1.0)).xyz : cardw + INSTANCE_CUSTOM.xyz;
	float kf = nz ? INSTANCE_CUSTOM.x : floor(INSTANCE_CUSTOM.w / 4.0);
	float up = nz ? CUSTOM0.w : INSTANCE_CUSTOM.w - kf * 4.0;
	int k = clamp(int(kf + 0.5), 0, 15);
	float bare = states[k].x;
	v_bl = states[k].y;
	v_col = cols[k].rgb;
	hue = fract(sin(dot(cw.xz, vec2(12.9898, 78.233))) * 43758.5453);
	float drop = fract(sin(dot(cardw.xz + cardw.y, vec2(39.346, 11.135))) * 24634.634);
	float dcam = length(cw - CAMERA_POSITION_WORLD);
	v_fade = fade_band > 0.0 ? smoothstep(near_d - fade_band, near_d, dcam) : 0.0;
	if (dcam > near_d || drop < bare * 1.02) {
		VERTEX = vec3(0.0);                        // far away: the far picture; in autumn / winter the tufts fall one by one
		wpos = cardw;
	} else {
		float kb = (1.0 - 0.75 * bare) / 60.0;
		float a = pf_boe(wind) * kb;
		float aw = pf_w() * kb;
		float st = pflanzen_wind.z;
		float s = sin(1.2 * pf_t() + aw + cw.x * 0.37 + cw.z * 0.21);
		float f = sin(4.3 * pf_t() + cw.z + (up - 1.0) * 3.0) * 0.25;
		vec3 sway = vec3((s + f) * a * st * 0.35 * up * (1.0 - 0.5 * gust_amt), 0.0, (s * 0.4) * a * st * 0.2 * up * (1.0 - 0.5 * gust_amt));
		vec3 vw0 = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		vec3 vw = vw0;
		if (gust_amt > 0.0) {
			float g = smoothstep(0.3, 0.8, texture(noise_tex, pf_welle(cw.xz, 0.02)).r);
			float lean = (0.3 + 1.1 * g) * a + sin(1.6 * pf_t() + aw + cw.x * 0.5) * 0.25 * a * g;
			sway += vec3(dir.x, 0.0, dir.y) * lean * st * 0.3 * up * gust_amt;
		}
		// the branch the card sits on (continuous in space: the bark tube under it moves the same way)
		sway += ast_sway(cardw, cw, a, dir, aw) * st;
		// leaves flutter about their own twig (broad leaves much more than needles); gusts make it stronger
		float fl_amp = 0.035 * min(a * 2.0 + 0.12, 1.3) * (1.0 - conifer * 0.75) * pflanzen_wind.w;
		vec3 rel = vw0 - cardw;
		float ph = drop * 6.2831 + 5.5 * pf_t() + 7.0 * aw;
		vec3 flutter = vec3(sin(ph), 0.6 * sin(ph * 1.37 + 1.0), -sin(ph * 0.83 + 2.0)) * fl_amp * (0.4 + length(rel));
		vw += sway + flutter;
		VERTEX += inverse(mat3(MODEL_MATRIX)) * (vw - vw0);
		wpos = vw;
	}
	// Grafik «Bäume nah» (22.12.2026): the normal of the crown. Conifers: away from the TRUNK (not from the centre of the
	// crown - the lower half of a tall tree pointed down and was black) and well upwards; broad-leaved: away from the centre,
	// never much downwards. v_ao: deep in the crown and low down it is darker (the light comes from above and outside).
	vec3 rel = wpos - cw;
	float rh = length(rel.xz);
	if (foto > 0.5) {
		if (conifer > 0.5) {
			outn = normalize(vec3(rel.x, 0.0, rel.z) / max(rh, 0.35) + vec3(0.0, 0.5, 0.0));
			v_ao = mix(0.5, 1.0, smoothstep(0.25, 1.6, length(cardw.xz - cw.xz))) * mix(0.82, 1.0, smoothstep(-4.0, 2.5, rel.y));
		} else {
			rel.y = max(rel.y, -0.35 * rh);
			outn = normalize(rel + vec3(0.0, 0.7, 0.0));
			v_ao = mix(0.6, 1.0, smoothstep(0.5, 2.2, length(cardw - cw))) * mix(0.85, 1.0, smoothstep(-1.5, 1.0, cardw.y - cw.y));
		}
	} else {
		outn = normalize(wpos - cw + vec3(0.0, 0.6, 0.0));
		v_ao = 1.0;
	}
	v_drop = drop;
	v_mitte = cw - vec3(0.0, 0.01, 0.0);
}

float dither(vec2 p) {
	return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715))));
}

void fragment() {
	if (v_fade > 0.0 && dither(FRAGCOORD.xy) < v_fade) {
		discard;                                   // cross-fade: the far picture takes over these pixels
	}
	vec3 col;
	float leafy = 1.0;
	if (foto > 0.5) {
		vec4 p = texture(foto_tex, UV);
		// alpha test that holds up in the small mipmaps (leaves would melt away in the distance)
		vec2 ts = UV * 512.0;
		float lodv = log2(max(max(length(dFdx(ts)), length(dFdy(ts))), 1.0));
		if (p.a < mix(0.5, 0.22, clamp(lodv / 4.0, 0.0, 1.0))) {
			discard;
		}
		float redish = smoothstep(1.12, 1.6, p.r / max(p.g, 0.002));
		leafy = 1.0 - redish;
		vec3 tint = v_col / max(foto_ref.rgb, vec3(0.004));
		col = p.rgb * mix(tint * foto_gain, vec3(0.85), redish);
		if (bluete_an < 0.5 && p.r > p.g * 2.0) {
			col = v_col * foto_gain * 0.8;          // alpine rose out of flower: leaves where the flowers were
		}
		float n = texture(noise_tex, wpos.xz * 0.15 + wpos.y * 0.1).r;
		// every tree its own green (darker / lighter, bluer / yellower), every spray a little different: depth in the crown
		col *= (0.82 + 0.36 * n) * mix(vec3(0.86, 0.9, 0.9), vec3(1.14, 1.1, 0.88), hue) * (0.86 + 0.28 * v_drop);
		if (conifer > 0.5) {
			col = mix(vec3(dot(col, vec3(0.3, 0.6, 0.1))), col, 0.74) * vec3(1.06, 1.0, 0.86);   // needles: dull and warm, not grass or sea green
		}
	} else {
		vec4 t = texture(leaf_tex, UV);
		if (t.a < 0.5) {
			discard;
		}
		float n = texture(noise_tex, wpos.xz * 0.15 + wpos.y * 0.1).r;
		vec3 leaf = v_col * (0.65 + 0.6 * n) * (0.35 + 0.7 * t.r);
		leaf *= mix(vec3(0.92, 1.0, 0.9), vec3(1.08, 1.02, 0.86), hue);
		col = mix(twig_col.rgb * (0.6 + 0.6 * t.r), leaf, step(0.5, t.g));
		leafy = step(0.5, t.g);
		if (t.b > 0.5 && t.g > 0.5) {
			col = bluete_an > 0.5 ? bluete_col.rgb * (0.55 + 0.6 * t.r) : leaf;
		}
	}
	float n2 = texture(noise_tex, wpos.xz * 0.15 + wpos.y * 0.1).r;
	if (v_bl > 0.0 && leafy > 0.5 && texture(noise_tex, wpos.xz * 1.7 + vec2(wpos.y * 1.3)).r > 1.0 - 0.45 * v_bl) {
		col = mix(vec3(0.86, 0.84, 0.82), vec3(0.88, 0.7, 0.76), n2);
	}
	// lit like a crown (normal out of the crown) with a bit of the card's own face: single sprays catch the light
	vec3 cn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz) * (FRONT_FACING ? 1.0 : -1.0);
	vec3 nw = normalize(outn * (foto > 0.5 ? 0.6 : 0.7) + cn * (foto > 0.5 ? 0.4 : 0.3));
	float inner = clamp(dot(outn, normalize(CAMERA_POSITION_WORLD - wpos)), 0.0, 1.0);
	float occ = (0.78 + 0.25 * inner) * v_ao;
	if (foto > 0.5) {
		occ *= mix(0.68, 1.0, smoothstep(-0.6, 0.35, cn.y));       // seen from below a spray is in its own shade
		// a spray is not a flat board: one half lighter than the other, darker along its own axis (22.12.2026, round 2)
		float fold = (UV.x - 0.5) * (v_drop > 0.5 ? 1.0 : -1.0);
		col *= (1.0 + 0.36 * fold) * mix(0.84, 1.0, smoothstep(0.0, 0.22, abs(UV.x - 0.5)));
	}
	// Round 2: the shade inside the crown dims the DIRECT light (light()), the light of the sky only a little - in the
	// evening / under clouds the forest was nearly black. Baking the far pictures: all of it in the colour.
	// (and the light of the sky counts 1.3 times: needles in the shade / at dusk are dark green, not black)
	float occ_a = bake_occ > 0.5 || foto < 0.5 ? occ : mix(1.0, occ, 0.4) * 1.3;
	f_dir = occ / occ_a;
	col *= occ_a;
	float sl = max(schnee, schnee_deckung(CAMERA_VISIBLE_LAYERS));      // Bergtal winter, or snow only in the window
	if (sl > 0.0) {
		// snow lies ON the sprays: on cards seen from above, thick along the axis of the spray, thinning to the needle tips;
		// from below the spray stays green and dark (round 2: before whole cards went white = hard white streaks)
		float top = smoothstep(0.15, 0.6, cn.y);
		if (sl > schnee && conifer < 0.5) {                    // broad leaves hang steeply: only in the window also the tufts on top of the crown
			top = max(top, smoothstep(0.55, 0.9, normalize(wpos - v_mitte).y) * 0.9);
		}
		float axis = 1.0 - smoothstep(0.1, 0.45, abs(UV.x - 0.5));
		// in clumps (about half a metre), and the needles still show through: never a flat white board
		float clump = mix(0.45, 1.0, smoothstep(0.3, 0.7, texture(noise_tex, wpos.xz * 0.6 + wpos.y * 0.4).r));   // soft: no zebra stripes
		float det = foto > 0.5 ? clamp(dot(texture(foto_tex, UV).rgb, vec3(0.3, 0.6, 0.1)) / max(dot(foto_ref.rgb, vec3(0.3, 0.6, 0.1)), 0.02), 0.35, 1.5) : 1.0;
		float sn = sl * top * clump * (0.45 + 0.55 * axis) * leafy * 0.9;
		col = mix(col, vec3(0.84, 0.87, 0.93) * (0.8 + 0.14 * det) * mix(0.75, 1.0, occ_a), sn);
	}
	col *= 1.0 - cloud_amt * smoothstep(0.52, 0.68, texture(noise_tex, (wpos.xz + cloud_off) * 0.0035).r);
	if (bake_normal > 0.5) {
		ALBEDO = vec3(0.0);
		EMISSION = nw * 0.5 + 0.5;
	} else {
		ALBEDO = col;
		NORMAL = normalize((VIEW_MATRIX * vec4(nw, 0.0)).xyz);
		ROUGHNESS = conifer > 0.5 ? 0.8 : 0.62;
		SPECULAR = conifer > 0.5 ? 0.2 : 0.4;
		BACKLIGHT = col * backlight_k * (1.0 - conifer * 0.6);
	}
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	DIFFUSE_LIGHT += (vec3(max(ndl, 0.0)) * f_dir + BACKLIGHT * max(-ndl, 0.0)) * ATTENUATION * LIGHT_COLOR / PI;
}
