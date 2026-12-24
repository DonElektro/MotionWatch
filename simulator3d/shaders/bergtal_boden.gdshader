// Ground of the «Bergtal» (bergtal.gd, 3D-4.x): the colour of each point comes from the height map (meadow, alpine meadow,
// forest floor, moor, scree, glacier, shore - vertex colour); the shader adds rock on steep ground (several kinds of rock),
// snow by height, slope, the side facing north and the season, the autumn colour of the grass, wet ground and puddles in
// the rain and the snow of the weather (like the other grounds). VERTEX is in valley coordinates (y = height above the north end).
shader_type spatial;
render_mode cull_back;

uniform sampler2D noise_tex;
uniform vec4 snow : source_color = vec4(0.93, 0.94, 0.96, 1.0);
uniform float snow_amount = 0.0;      // weather «Schnee» (main.gd)
uniform float wet = 0.0;
uniform float puddle = 0.0;
uniform float snow_line = 900.0;      // season: above this height the ground is white (valley height, m)
uniform float snow_cover = 0.0;       // season: 1 = everything white (winter), except steep rock
uniform vec3 grass_tint = vec3(1.0);  // season: spring fresh, summer, autumn brown-yellow
uniform float detail = 1.0;
#include "res://shaders/gras_boden.gdshaderinc"
#include "res://shaders/boden_relief.gdshaderinc"
#include "res://shaders/fenster_ton.gdshaderinc"
// K3 (31.10.2026): rooms in the hill (bunker, cave - bergtal_orte.gd): the ground is not drawn inside them. Only in a copy
// of this shader with «#define CLIPS» (bergtal.gd clip_ground) on the few chunks with such a room (discard costs a little).
// clip_a = (centre x, centre z, half x, half z), clip_b = (cos, sin of the turn, floor y, ceiling y), all in valley coordinates
uniform int clip_n = 0;
uniform vec4 clip_a[8];
uniform vec4 clip_b[8];

// Foto-Texturen (3.30, Texturen aus eigenen Fotos von Elektro; bergtal_texturen.gd): Schalter «Foto-Texturen»
// (main.foto_tex), nie in Lite (photo = 0: alles wie vorher, es wird keine Textur gelesen). Die Fotos geben nur die Struktur
// und einen Teil der Farbe: Farbe der Zone (Vertex-Farbe) × Foto / Mittelwert des Fotos (avg_*) - so bleiben Zonen,
// Jahreszeit und die Farben der anderen Teile stimmig. Gegen sichtbare Wiederholung: zwei Kacheln mit Versatz und Hash-Drehung je Fleck
// (Index aus dem Rauschen, weich überblendet), ein zweiter, grosser Massstab desselben Fotos (big_scale) und Makro-Flecken
// (zwei Wiesen gemischt, grosses Rauschen). Fels: ohne Drehung (die Schichten bleiben waagrecht), zweiter Massstab 31 m.
uniform float photo = 0.0;
uniform sampler2D t_wiese : source_color, repeat_enable, filter_linear_mipmap_anisotropic;      // wiese_alp_01 (scharf)
uniform sampler2D t_wiese2 : source_color, repeat_enable, filter_linear_mipmap_anisotropic;     // wiese_hellgruen_01
uniform sampler2D t_alp : source_color, repeat_enable, filter_linear_mipmap_anisotropic;        // wiese_alp_steinig_01
uniform sampler2D t_geroell : source_color, repeat_enable, filter_linear_mipmap_anisotropic;    // geroell_gras_02
uniform sampler2D t_rose : source_color, repeat_enable, filter_linear_mipmap_anisotropic;       // zwergstrauch_alpenrose_01
uniform sampler2D t_fels : source_color, repeat_enable, filter_linear_mipmap_anisotropic;       // fels_kalk_grau_01
uniform sampler2D t_fels2 : source_color, repeat_enable, filter_linear_mipmap_anisotropic;      // fels_platte_hell_01
uniform sampler2D t_wald : source_color, repeat_enable, filter_linear_mipmap_anisotropic;       // wald_von_oben_02 (unscharf: nur Makro)
uniform vec3 avg_wiese = vec3(0.5);
uniform vec3 avg_wiese2 = vec3(0.5);
uniform vec3 avg_alp = vec3(0.5);
uniform vec3 avg_geroell = vec3(0.5);
uniform vec3 avg_rose = vec3(0.5);
uniform vec3 avg_fels = vec3(0.5);
uniform vec3 avg_fels2 = vec3(0.5);
uniform vec3 avg_wald = vec3(0.5);

varying vec3 lpos;
varying vec3 lnrm;
varying vec3 wpos;
varying vec2 steep_n;      // (x, z) of the steepest normal at the point (bergtal.gd chunk_mesh, UV; 0 = no such data)

// one photo without visible repetition: two copies with an offset per patch (index from the noise), blended softly
// (I. Quilez «texture repetition» 3). textureGrad with the derivatives of the plain uv: no seams at the patch borders.
// dx, dy: the derivatives of uv - taken outside the branches (no derivatives in non-uniform control flow)
// rot = 1: each patch also turned by a hash angle (grass, scree from above); rot = 0: no turn (rock layers stay level)
vec2 rot_h(vec2 v, float h) {
	float a = fract(sin(h * 12.9898) * 43758.5453) * 6.2831;
	float cs = cos(a);
	float sn = sin(a);
	return vec2(cs * v.x - sn * v.y, sn * v.x + cs * v.y);
}

// the mean colour of a photo, read from its smallest mip level (1 × 1): in the same colour space as the samples, so
// photo / mean is 1 on average in every renderer (the avg_* uniforms from bergtal_texturen.gd are only a fallback note)
vec3 mean_of(sampler2D t) {
	return max(textureLod(t, vec2(0.5), 12.0).rgb, vec3(0.01));
}

vec3 tex_var(sampler2D t, vec2 uv, vec2 dx, vec2 dy, float k, float rot) {
	float l = k * 8.0;
	float ia = floor(l);
	float f = fract(l);
	vec2 oa = sin(vec2(3.0, 7.0) * ia);
	vec2 ob = sin(vec2(3.0, 7.0) * (ia + 1.0));
	float ha = (ia + 0.37) * rot;
	float hb = (ia + 1.37) * rot;
	vec3 ca = textureGrad(t, rot_h(uv, ha) + oa, rot_h(dx, ha), rot_h(dy, ha)).rgb;
	vec3 cb = textureGrad(t, rot_h(uv, hb) + ob, rot_h(dx, hb), rot_h(dy, hb)).rgb;
	return mix(ca, cb, smoothstep(0.2, 0.8, f - 0.1 * dot(ca - cb, vec3(1.0))));
}

// second scale: the same photo about 4.3× bigger, only as a soft brightness pattern (breaks the grid seen from afar)
vec3 big_scale(sampler2D t, vec2 uv, vec2 dx, vec2 dy, vec3 avg, float s) {
	vec3 b = textureGrad(t, rot_h(uv, 5.1) / 4.3 + 0.41, rot_h(dx, 5.1) / 4.3, rot_h(dy, 5.1) / 4.3).rgb;
	return mix(vec3(1.0), b / max(avg, vec3(0.01)), s);
}

// the structure of a photo on the colour of the zone: c × (photo / its mean), plus a part of the photo's own colour
vec3 on_photo(vec3 c, vec3 t, vec3 avg, float s, float own) {
	vec3 r = c * mix(vec3(1.0), t / max(avg, vec3(0.01)), s);
	return mix(r, t * dot(c, vec3(0.333)) / max(dot(avg, vec3(0.333)), 0.01), own);
}

void vertex() {
	lpos = VERTEX;
	lnrm = NORMAL;
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	steep_n = UV;
}

void fragment() {
#ifdef CLIPS
	for (int k = 0; k < clip_n; k++) {
		vec2 d = lpos.xz - clip_a[k].xy;
		vec2 q = vec2(d.x * clip_b[k].x - d.y * clip_b[k].y, d.x * clip_b[k].y + d.y * clip_b[k].x);
		if (abs(q.x) < clip_a[k].z && abs(q.y) < clip_a[k].w && lpos.y > clip_b[k].z && lpos.y < clip_b[k].w) {
			discard;
		}
	}
#endif
	vec3 c = pow(COLOR.rgb, vec3(2.2));            // vertex colours are sRGB
	float rockable = COLOR.a;
	float slope = 1.0 - clamp(lnrm.y, 0.0, 1.0);
	// Grafik Schritt 3 (boden_relief.gdshaderinc): relief offsets of the normal (valley coordinates), derivatives outside branches
	vec3 dn = vec3(0.0);
	vec3 dpx = dFdx(lpos);
	vec3 dpy = dFdy(lpos);
	float dcam = length(wpos - CAMERA_POSITION_WORLD);
	float rnear = relief * (1.0 - smoothstep(180.0, 420.0, dcam));    // the new materials only near (far: as before)
	// the real steepness here (steep_n: the steeper one-sided slope at each point of the mesh, bergtal.gd chunk_mesh). The
	// normals of the mesh are smoothed over 8 m: a stream bank or a step of 3 m counts as gentle there, and everything
	// projected from above was drawn out into long streaks on it. nrm decides the sides of the three-sided materials;
	// bank = much steeper than the smoothed ground (a bank: earth and thin grass instead of meadow or cliff)
	vec3 nrm = normalize(lnrm);
	float bank = 0.0;
	float vslope = slope;
	float sg = slope;
	if (relief > 0.5) {
		vec3 ng = vec3(steep_n.x, sqrt(max(1.0 - dot(steep_n, steep_n), 0.0)), steep_n.y);
		sg = max(slope, 1.0 - ng.y);
		// (only where it is really steep, from about 40°: the small bumps of the meadows stay meadow)
		float steep_k = smoothstep(0.24, 0.42, sg) * rnear;
		bank = smoothstep(0.2, 0.4, sg - slope) * steep_k;
		slope = mix(slope, sg, 0.75 * steep_k);
		// the sides of the three-sided materials: the face itself (its normal from the derivatives - exact, so nothing is
		// stretched; only the weights jump a little from triangle to triangle)
		vec3 gn = cross(dpx, dpy);
		float gl = length(gn);
		if (gl > 1e-14) {
			gn = gn / gl * (gn.y < 0.0 ? -1.0 : 1.0);
			nrm = normalize(mix(nrm, gn, rnear));
		}
	}
	float fine = texture(noise_tex, lpos.xz * 0.7).r;
	float mid = texture(noise_tex, lpos.xz * 0.06).r;
	// K3: steep walls (gorge, cliffs) - the pattern along the wall instead of from above (no long streaks); Lite: off
	if (detail > 0.5 && slope > 0.3) {
		vec2 t = normalize(vec2(-lnrm.z, lnrm.x) + vec2(0.0001, 0.0));
		vec2 wuv = vec2(dot(lpos.xz, t), lpos.y);
		float ws = smoothstep(0.3, 0.55, slope);
		fine = mix(fine, texture(noise_tex, wuv * 0.7).r, ws);
		mid = mix(mid, texture(noise_tex, wuv * 0.06).r, ws);
	}
	float big = texture(noise_tex, lpos.xz * 0.0045).r;
	if (relief > 0.5) {
		// the fine pattern from the side on steep faces (no streaks)
		vec2 suv = abs(nrm.x) > abs(nrm.z) ? lpos.zy : lpos.xy;
		fine = mix(fine, textureLod(noise_tex, suv * 0.7, 0.0).r, smoothstep(0.3, 0.55, slope) * rnear);
	}
	float ndv = clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0);
	// grass: the season
	float green = smoothstep(0.0, 0.05, c.g - max(c.r, c.b) * 0.98);
	float pk = 0.0;                                 // Foto-Texturen: how much photo here (for the fine noise below)
	vec3 czone = c;                                 // Schritt 4: the colour of the zone (the grass tufts of boden_nah.gd have it)
	float dry_v = 0.5;
	float grassy_v = 0.0;
	float forest_v = 0.0;                           // Schritt 3: forest here (steep forest ground: earth, not bare rock)
	if (photo > 0.5) {
		// zones from the vertex colour (sRGB): grass (meadow, alp, golden slopes), stones (scree, shore), forest floor
		vec3 s0 = COLOR.rgb;
		float sat = max(s0.r, max(s0.g, s0.b)) - min(s0.r, min(s0.g, s0.b));
		float grassy = smoothstep(0.1, 0.2, s0.g - s0.b);
		float forest = smoothstep(0.34, 0.27, s0.r) * smoothstep(0.31, 0.26, s0.g) * smoothstep(0.05, 0.09, s0.g - s0.b);
		// (with the relief also the half-stony zones: boulder field, shore, the high alp - they had no material at all)
		float stony = smoothstep(mix(0.085, 0.17, relief), mix(0.035, 0.09, relief), sat) * smoothstep(0.38, 0.5, s0.r);
		grassy *= 1.0 - forest;
		forest_v = forest * rnear;
		grassy_v = grassy;
		float k1 = texture(noise_tex, lpos.xz * 0.011).r;            // index of the patches (repetition)
		float k2 = texture(noise_tex, lpos.xz * 0.0031 + 0.37).r;    // macro: lush or dry meadow
		float dist = length(wpos - CAMERA_POSITION_WORLD);
		vec2 gx = dFdx(lpos.xz);                                     // derivatives for textureGrad (see tex_var)
		vec2 gy = dFdy(lpos.xz);
		float rn = texture(noise_tex, lpos.xz * 0.009 + 0.71).r;
		float near = 1.0 - smoothstep(250.0, 700.0, dist);           // far away: only the colour of the zone
		vec3 g = c;
		if (grassy > 0.01) {
			vec3 wa = tex_var(t_wiese, lpos.xz / 3.2, gx / 3.2, gy / 3.2, k1, 1.0)
					* big_scale(t_wiese, lpos.xz / 3.2, gx / 3.2, gy / 3.2, mean_of(t_wiese), 0.45);
			vec3 wb = tex_var(t_wiese2, lpos.xz / 6.5 + 0.21, gx / 6.5, gy / 6.5, k2 * 1.7, 1.0);
			float lush = smoothstep(0.38, 0.62, k2 + 0.25 * (mid - 0.5));
			vec3 gm = mix(on_photo(c, wa, mean_of(t_wiese), 0.9, 0.25), on_photo(c, wb, mean_of(t_wiese2), 0.85, 0.2), lush * 0.6);
			if (rnear > 0.01) {
				// Schritt 3: grazed / dry patches with soil between the tufts (more on steeper, higher ground), and the
				// relief of the meadow everywhere (light)
				vec3 dr;
				float hr;
				vec3 ra = rf_flat(t_rasen, t_rasen_nh, lpos.xz, gx, gy, 2.6, k1 * 1.2, c * 1.05, 0.08, dr, hr);
				float pat = smoothstep(0.5, 0.72, rn * 0.55 + fine * 0.2 + slope * 0.9 + 0.25 * (k2 - 0.5) + 0.15 * (hr - 0.5));
				gm = mix(gm, ra, pat * 0.4 * rnear);       // (0.9 with much of the photo's own soil colour: grey slabs between the tufts)
				dn += dr * (0.35 + 0.45 * pat) * grassy * rnear;
			}
			if (relief > 0.5) {
				// Schritt 3: a meadow is never one green - lush dark patches (hollows, dung) and dry, yellowish ones
				// (knolls, thin soil), in big soft patches with a finer edge; all distances (no line where rnear ends)
				float dry = smoothstep(0.32, 0.7, rn * 0.55 + k2 * 0.45 + 0.35 * (mid - 0.5) + 0.5 * vslope);
				gm *= mix(vec3(0.78, 0.9, 0.78), vec3(1.2, 1.08, 0.72), dry);
				dry_v = dry;
			}
			// high up: the stony alpine meadow
			float hi = smoothstep(300.0, 560.0, lpos.y + 90.0 * (big - 0.5));
			if (hi > 0.01) {
				vec3 al = tex_var(t_alp, lpos.xz / 3.6 + 0.5, gx / 3.6, gy / 3.6, k1 * 1.3, 1.0);
				gm = mix(gm, on_photo(c, al, mean_of(t_alp), 0.9, 0.25), hi);
			}
			// dwarf shrubs (alpine roses, bilberries) in patches on the ridges, not on steep rock
			float rose = smoothstep(330.0, 420.0, lpos.y) * (1.0 - smoothstep(640.0, 720.0, lpos.y))
					* smoothstep(0.55, 0.68, rn + 0.2 * (mid - 0.5))
					* (1.0 - smoothstep(0.25, 0.4, slope));
			if (rose > 0.01) {
				vec3 ro = tex_var(t_rose, lpos.xz / 3.0 + 0.13, gx / 3.0, gy / 3.0, k1 * 0.7, 1.0);
				gm = mix(gm, on_photo(c, ro, mean_of(t_rose), 1.0, 0.6) * mix(vec3(1.0), grass_tint, 0.5), rose);
			}
			g = mix(g, gm, grassy);
		}
		if (stony > 0.01) {
			vec3 st = tex_var(t_geroell, lpos.xz / 4.2 + 0.77, gx / 4.2, gy / 4.2, k1 * 1.1, 1.0)
					* big_scale(t_geroell, lpos.xz / 4.2, gx / 4.2, gy / 4.2, mean_of(t_geroell), 0.4);
			vec3 sg = on_photo(c, st, mean_of(t_geroell), 0.95, 0.2);
			if (rnear > 0.01) {
				// Schritt 3: real scree (grey angular stones with relief); the owner's photo (grass in the scree) where it is
				// less stony, decided by the height of the stones
				vec3 ds;
				float hs;
				vec3 sc = rf_flat(t_schutt, t_schutt_nh, lpos.xz, gx, gy, 2.2, k1 * 1.1, c * 0.62, 0.3, ds, hs);
				float far2 = smoothstep(5.0, 22.0, dcam) * 0.75;
				if (far2 > 0.01) {
					// from a few metres on the small stones melt into one grey: the same scree bigger (blocks of 30–60 cm)
					vec3 ds2;
					float hs2;
					vec3 sc2 = rf_flat(t_schutt, t_schutt_nh, lpos.xz + 3.7, gx, gy, 9.5, k1 * 0.7 + 0.4, c * 0.62, 0.3, ds2, hs2);
					sc = mix(sc, sc2, far2);
					ds = mix(ds, ds2, far2);
					hs = mix(hs, hs2, far2);
				}
				sc *= mix(0.4, 1.15, smoothstep(0.1, 0.75, hs));              // dark between the stones
				sc *= mix(vec3(0.8, 0.79, 0.78), vec3(1.08, 1.06, 1.0), smoothstep(0.3, 0.7, rn));   // older, darker / fresh, light
				sc = mix(sc, sc * vec3(1.12, 1.0, 0.8), smoothstep(0.55, 0.75, k2) * 0.4);          // a little ochre
				float sw = rf_hb(clamp(stony * 1.2 - 0.25 * (mid - 0.5), 0.0, 1.0), 0.5, hs, 0.12) * rnear;
				sg = mix(sg, sc, sw);
				dn += ds * 1.2 * stony * rnear;
			}
			g = mix(g, sg, stony);
		}
		if (forest > 0.01) {                              // the forest seen from far (above): crowns, gaps
			vec3 fw = textureGrad(t_wald, lpos.xz / 95.0, gx / 95.0, gy / 95.0).rgb;
			float fd = smoothstep(40.0, 160.0, dist);
			g = mix(g, on_photo(c, fw, mean_of(t_wald), 0.8, 0.3), forest * fd);
			// Vorschaubilder 22.11.2026: near the floor under the trees was the bare zone colour (flat, dark, no structure);
			// now the structure of the scree photo on the forest colour (stones, needles, twigs), a little lighter
			vec3 fb = tex_var(t_geroell, lpos.xz / 2.6 + 0.29, gx / 2.6, gy / 2.6, k1 * 0.9, 1.0);
			g = mix(g, on_photo(c * 1.25, fb, mean_of(t_geroell), 1.0, 0.08), forest * (1.0 - fd));
			if (rnear > 0.01) {
				// Schritt 3: the forest floor near - soil with needles, twigs and small stones (relief), moss in patches
				vec3 df;
				float hf;
				float mossk = smoothstep(0.5, 0.68, rn + 0.3 * (mid - 0.5));
				vec3 fe = rf_flat(t_erde, t_erde_nh, lpos.xz, gx, gy, 2.4, k1 * 0.9, mix(c * 1.9 + vec3(0.012, 0.006, 0.0), vec3(0.05, 0.085, 0.022), mossk), 0.25, df, hf);
				fe *= mix(0.6, 1.15, smoothstep(0.15, 0.8, hf));
				float fw = forest * (1.0 - fd) * rnear;
				g = mix(g, fe, fw);
				dn += df * fw;
			}
		}
		pk = near * max(grassy, max(stony, forest * 0.5));
		c = mix(c, g, near);
	}
	c = mix(c, c * grass_tint, green);
	if (relief > 0.5) {
		// Schritt 4: where the grass tufts stand (near the camera, boden_nah.gd) the ground between them is the shade at
		// their feet - the same green, darker. Before, the light, greyish photo showed through as bare patches.
		float nk = (1.0 - smoothstep(20.0, 42.0, dcam)) * max(green, grassy_v) * (1.0 - smoothstep(0.2, 0.3, slope));
		vec3 under = czone * grass_tint * mix(vec3(0.78, 0.9, 0.78), vec3(1.2, 1.08, 0.72), dry_v) * 0.8;
		// (keeps the structure of the photo: its brightness relative to the zone colour)
		float lum = clamp(dot(c, vec3(0.3, 0.55, 0.15)) / max(dot(czone, vec3(0.3, 0.55, 0.15)), 0.01), 0.6, 1.5);
		c = mix(c, under * lum * (0.85 + 0.3 * fine), nk * 0.7);
	}
	c = fenster_gruen(c, max(max(green, grassy_v), forest_v * 0.7), CAMERA_VISIBLE_LAYERS);      // (only the window of the player, bergtal_stil.gd)
	// rock on steep ground («wie auf den Fotos», Stockhorn): mostly light grey limestone in oblique layers (darker grey
	// bands between), a little rusty iron and dark serpentine (big noise); same cost as before
	vec3 gneis = vec3(0.24, 0.235, 0.22);
	vec3 kalk = vec3(0.46, 0.45, 0.42);
	vec3 rost = vec3(0.24, 0.15, 0.10);
	vec3 serp = vec3(0.09, 0.11, 0.09);
	vec3 rock = mix(kalk, gneis, smoothstep(0.62, 0.74, fract(dot(lpos, vec3(0.006, 0.014, -0.004)) + big * 0.8)));
	rock = mix(rock, rost, smoothstep(0.66, 0.74, big) * 0.6);
	rock = mix(rock, serp, smoothstep(0.34, 0.26, big) * 0.6);
	rock = mix(rock, kalk * 1.12, smoothstep(520.0, 760.0, lpos.y) * 0.6);     // the high walls and summits: light
	rock *= 0.75 + 0.5 * mid + 0.25 * (fine - 0.5);
	if (detail > 0.5 && slope > 0.3) {
		// water streaks down the walls (dark, vertical) - not in Lite
		vec2 t2 = normalize(vec2(-lnrm.z, lnrm.x) + vec2(0.0001, 0.0));
		float streak = texture(noise_tex, vec2(dot(lpos.xz, t2) * 0.11, lpos.y * 0.004)).r;
		rock *= 1.0 - mix(0.35, 0.16, relief) * smoothstep(0.58, 0.75, streak);   // (with the rock photo of Schritt 3: fainter)
	}
	// (Schritt 3, far away: the edge between meadow and rock softer and less regular - on the coarse far mesh the sharp
	// edge drew zigzag rows across the mountains; the far rock a little darker, the haze lightens it again)
	float far_k = relief * smoothstep(250.0, 800.0, dcam);
	float rk = smoothstep(0.2 - 0.05 * far_k, 0.36 + 0.12 * far_k, slope + 0.08 * (mid - 0.5)
			+ 0.12 * far_k * (texture(noise_tex, lpos.xz * 0.009 + 0.71).r - 0.5)) * rockable;
	rock *= 1.0 - 0.18 * far_k;
	if (photo > 0.5) {                              // (uniform: in Lite nothing of this runs)
		// Foto-Texturen: limestone wall along the wall (like the noise above), light slabs high up; the colours of the
		// procedural rock (bands, rust, serpentine) stay as the colour, the photo gives cracks, ledges and shadows
		// projected onto the slope itself (level tangent T, down-slope B): no stretching on half-steep ground
		vec3 t3 = normalize(vec3(-lnrm.z, 0.0, lnrm.x) + vec3(0.0001, 0.0, 0.0));
		vec3 b3 = normalize(cross(normalize(lnrm), t3));
		vec2 ruv = vec2(dot(lpos, t3), dot(lpos, b3));
		vec2 rx = dFdx(ruv);
		vec2 ry = dFdy(ruv);
		float k3 = texture(noise_tex, ruv * 0.013 + 0.5).r;
		vec3 rock0 = rock;                          // the procedural colour (Schritt 3 tints its own photo with it)
		if (rk > 0.01 && rnear < 0.99) {
			vec3 fa = tex_var(t_fels, ruv / 9.0, rx / 9.0, ry / 9.0, k3, 0.0);
			vec3 fb = textureGrad(t_fels, ruv / 31.0 + 0.3, rx / 31.0, ry / 31.0).rgb;   // second scale: big structure
			vec3 fr = on_photo(rock, fa, mean_of(t_fels), 0.85, 0.05) * mix(vec3(1.0), fb / max(mean_of(t_fels), vec3(0.01)), 0.35);
			float hl = smoothstep(480.0, 720.0, lpos.y + 100.0 * (big - 0.5)) * 0.8;
			if (hl > 0.01) {
				vec3 fp = tex_var(t_fels2, ruv / 6.0 + 0.6, rx / 6.0, ry / 6.0, k3 * 1.4, 0.0);
				fr = mix(fr, on_photo(rock, fp, mean_of(t_fels2), 0.9, 0.3), hl);
			}
			rock = mix(rock, fr, 1.0 - smoothstep(350.0, 900.0, length(wpos - CAMERA_POSITION_WORLD)) * 0.6);
			pk = max(pk, rk);
		}
		if (rk > 0.01 && rnear > 0.01) {
			// Schritt 3: limestone with relief from three sides (no stretching on the walls); the procedural colours (bands,
			// rust, serpentine) stay the tint; the owner's rock photo stays the big structure (31 m); its height decides the edge
			vec3 dk;
			float hk;
			// (rock0 × 0.72: the light limestone burned out to white in the noon sun, and no relief was left to see)
			vec3 fk = rf_rock(lpos, dpx, dpy, nrm, 6.5, k3, rock0 * 0.72, dk, hk);
			float far3 = smoothstep(25.0, 90.0, dcam) * 0.7;
			if (far3 > 0.01) {
				// from afar the same rock bigger (ledges and cracks of metres instead of a fine grain)
				vec3 dk2;
				float hk2;
				vec3 fk2 = rf_rock(lpos + 11.0, dpx, dpy, nrm, 27.0, k3 + 0.5, rock0 * 0.72, dk2, hk2);
				fk = mix(fk, fk2, far3);
				dk = mix(dk, dk2, far3);
				hk = mix(hk, hk2, far3);
			}
			fk *= mix(0.6, 1.1, smoothstep(0.15, 0.8, hk));                   // dark in the cracks
			if (bank > 0.01 || forest_v > 0.01) {
				// a bank in the meadow (stream, step, path cut): thin grass with soil, bare earth with stones where it is
				// steepest - from three sides, not a cliff
				vec3 db;
				float hb;
				vec3 eb = rf_tri(t_erde, t_erde_nh, lpos, dpx, dpy, nrm, 2.6, k3 * 1.3, vec3(0.2, 0.155, 0.11) * (0.8 + 0.4 * mid), db, hb);
				vec3 dg;
				float hg;
				vec3 gb = rf_tri(t_rasen, t_rasen_nh, lpos, dpx, dpy, nrm, 2.9, k3 * 0.9 + 0.2, c * 1.05, dg, hg);
				float ew = max(rf_hb(clamp((sg - 0.42) * 3.0 + (mid - 0.5) * 0.9 + 0.35, 0.0, 1.0), hg, hb, 0.2), forest_v);
				eb = mix(gb, eb, ew);
				db = mix(dg, db, ew);
				hb = mix(hg, hb, ew);
				float bw = max(bank * 0.92, forest_v * 0.88 * (1.0 - smoothstep(0.5, 0.7, slope)));   // (real cliffs in the forest stay rock)
				fk = mix(fk, eb, bw);
				dk = mix(dk, db, bw);
				hk = mix(hk, hb, bw);
			}
			float rkh = clamp(rk + (hk - 0.5) * 1.4 * rk * (1.0 - rk) * 4.0, 0.0, 1.0);
			// earth and small stones at the foot of the rock (the band between meadow and wall)
			float foot = smoothstep(0.15, 0.6, 4.0 * rk * (1.0 - rk)) * (1.0 - smoothstep(0.3, 0.6, rkh));
			if (foot > 0.01) {
				vec3 de;
				float he;
				vec3 ea = rf_flat(t_erde, t_erde_nh, lpos.xz, dpx.xz, dpy.xz, 2.0, k3 * 1.3, c * 0.9 + rock * 0.25, 0.45, de, he);
				float fw = rf_hb(foot * 0.85, 0.5, he, 0.15) * rnear;
				c = mix(c, ea, fw);
				dn = mix(dn, de, fw);
			}
			rock = mix(rock, fk, rnear);
			rk = mix(rk, rkh, rnear);
			dn = mix(dn, dk * 1.3, rk * rnear);
			pk = max(pk, rk);
		}
	}
	if (relief > 0.5) {
		// seen flat (far over the meadow) grass shows the sides of its blades: lighter, a little yellow; straight down
		// one looks between the tufts (darker)
		float gz = pow(1.0 - ndv, 3.0);
		c = mix(c, c * vec3(1.3, 1.24, 1.0) + vec3(0.012, 0.012, 0.0), gz * 0.6 * green);
		c *= mix(1.0, 0.88, green * ndv * ndv);
	}
	c = mix(c, rock, rk);
	c = p2_boden(c, wpos.xz, length(wpos - CAMERA_POSITION_WORLD), green * (1.0 - rk), 0.0, noise_tex);   // Paket 2 (own photos: no near photo)
	// snow: above the snow line (lower on the side facing north), never on very steep rock
	float north = clamp(-lnrm.z, 0.0, 1.0);
	float line = snow_line - 90.0 * north + 60.0 * (big - 0.5);
	float sk = max(snow_cover, smoothstep(line, line + 50.0, lpos.y));
	sk = max(sk, snow_amount);
	sk *= 1.0 - smoothstep(0.32, 0.5, slope + 0.1 * (fine - 0.5));
	sk *= smoothstep(0.0, 0.2, rockable + 0.25);   // the lake bed stays (the water lies on it)
	c = mix(c, snow.rgb * (0.9 + 0.1 * fine), clamp(sk, 0.0, 1.0));
	// near the camera a fine pattern
	c *= 1.0 + detail * (0.22 * (fine - 0.5) * (1.0 - 0.7 * pk) + 0.18 * (mid - 0.5)) * (1.0 - 0.7 * sk);
	float pd = puddle * smoothstep(0.30, 0.22, texture(noise_tex, lpos.xz * 0.012).r + 0.15 * (mid - 0.5)) * (1.0 - green * 0.6) * (1.0 - smoothstep(0.05, 0.12, slope));
	if (relief > 0.5) {
		// Schritt 3: the relief of the materials (fades with distance and under snow and puddles)
		float nf = (1.0 - smoothstep(90.0, 300.0, dcam)) * (1.0 - 0.85 * clamp(sk, 0.0, 1.0)) * (1.0 - pd);
		vec3 nl = normalize(normalize(lnrm) + dn * nf);
		NORMAL = normalize((VIEW_MATRIX * (MODEL_MATRIX * vec4(nl, 0.0))).xyz);
	}
	ALBEDO = mix(clamp(c, 0.0, 1.0) * (1.0 - 0.35 * wet * (1.0 - sk)), vec3(0.05, 0.055, 0.06), pd);
	ROUGHNESS = mix(mix(0.95, 0.4, wet), 0.04, pd) * (1.0 - 0.15 * sk);
	SPECULAR = mix(fenster_matt(0.5, CAMERA_VISIBLE_LAYERS), 0.9, pd);
}
