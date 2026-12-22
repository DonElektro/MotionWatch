// Bergsee im «Bergtal» (bergtal_landschaft.gd, «wie auf den Fotos», nicht in Lite): türkis bis smaragdgrün, in der Tiefe
// dunkel, am flachen Ufer hell und klar mit sichtbarem Grund (Steine, Sand) und leicht grünlichem Rand, dazu die
// Spiegelung von Wald und Fels ringsum. Die Spiegelung kommt aus einem Horizont-Profil des Sees (128 Richtungen: Farbe des
// Landes und sein Höhenwinkel, einmal berechnet) - keine zweite Kamera. Der Himmel im Spiegel kommt wie bisher von der
// Umgebung (Glanz). wellen_k = 0: die Oberfläche bewegt sich nicht.
// UV.x = wie weit draussen (0 Mitte … 1 Ufer), VERTEX in Tal-Koordinaten.
shader_type spatial;
render_mode cull_back;

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D horizon : repeat_enable, filter_linear;
uniform float spring = 0.0;          // Schmelzwasser: etwas milchiger
// Foto-Texturen (3.30, eigenes Foto von Elektro, bergtal_texturen.gd): nur der Grund am flachen Ufer (Steine, Algen);
// das Wasser selbst (Farbe, Spiegelung) bleibt wie in 3.16. photo = 0: wie vorher.
uniform float photo = 0.0;
uniform sampler2D t_grund : source_color, repeat_enable, filter_linear_mipmap_anisotropic;    // wasser_seegrund_flach_01
uniform vec3 avg_grund = vec3(0.5);
// «5 Wasser» (grafik_natur.gd, 21.12.2026): feine Wellen im Wind, Glitzern in der Sonne, die Spiegelung zittert leicht.
// wellen_k = 0: still wie bisher (Lite).
uniform sampler2D wellen : hint_normal, repeat_enable, filter_linear_mipmap;
uniform float wellen_k = 0.0;
uniform float wind_k = 0.3;           // 0 still … 1 starker Wind
uniform sampler2D tiefe : hint_depth_texture, filter_nearest;
uniform sampler2D bild_tex : hint_screen_texture, filter_linear, repeat_disable;
uniform float gl = 1.0;               // 1 = OpenGL (Tiefe -1 … 1, Bild in sRGB), 0 = Vulkan
uniform vec3 sonne_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 sonne_licht : source_color = vec3(0.0);
uniform vec3 sky_top : source_color = vec3(0.25, 0.45, 0.8);
uniform vec3 sky_hor : source_color = vec3(0.7, 0.78, 0.88);

varying vec3 lpos;
varying vec3 lcam;
varying float e;

vec3 bild(mat4 proj, vec3 q) {
	vec4 c = proj * vec4(q, 1.0);
	return vec3(c.xy / c.w * 0.5 + 0.5, c.w);
}

float tiefe_z(mat4 inv, vec2 uv, float d) {
	vec4 v = inv * vec4(uv * 2.0 - 1.0, gl > 0.5 ? d * 2.0 - 1.0 : d, 1.0);
	return v.z / max(v.w, 1e-7);
}

void vertex() {
	lpos = VERTEX;
	e = UV.x;
	lcam = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
}

void fragment() {
	vec3 v = normalize(lcam - lpos);                       // to the camera (valley coordinates)
	float cosv = clamp(v.y, 0.0, 1.0);
	float rn = texture(noise_tex, lpos.xz * 0.35).r - 0.5;
	float rn2 = texture(noise_tex, lpos.xz * 0.09 + vec2(0.3)).r - 0.5;
	vec3 wn = vec3(0.5, 0.5, 1.0);
	if (wellen_k > 0.001) {
		vec2 dr = vec2(0.8, 0.35) * (0.25 + wind_k);
		vec3 a = texture(wellen, lpos.xz * 0.11 + TIME * dr * 0.05).rgb;
		vec3 b = texture(wellen, lpos.xz * 0.37 - TIME * dr.yx * 0.08 + vec2(0.4)).rgb;
		vec3 c = texture(wellen, lpos.xz * 0.023 + TIME * dr * 0.012 + vec2(0.7)).rgb;
		wn = normalize((a + b * 0.7 + c * 0.6) / 2.3 * 2.0 - 1.0);
		// Windflecken: Stellen mit mehr Kräuselung, dazwischen glatt
		float gust = smoothstep(0.35, 0.75, texture(noise_tex, lpos.xz * 0.006 + TIME * dr * 0.002).r);
		float k = wellen_k * (0.35 + 0.65 * gust) * (0.4 + wind_k) * 0.25;   // flache Wellen (wenige Grad)
		rn += wn.x * 0.9 * k;
		rn2 += wn.y * 0.9 * k;
		wn = normalize(mix(vec3(0.0, 0.0, 1.0), wn, k)) * 0.5 + 0.5;
	}
	// the mirror: the reflected ray, a little wobbly (small waves, standing still)
	vec3 r = vec3(-v.x, v.y, -v.z);
	r.xz += vec2(rn, rn2) * 0.035;
	float az = atan(r.x, r.z);
	float el = asin(clamp(r.y, -1.0, 1.0)) / 1.5707963;
	vec4 hz = texture(horizon, vec2(az / 6.2831853 + 0.5, 0.5));
	float tips = (texture(noise_tex, vec2(az * 3.0, 0.37)).r - 0.5) * 0.025;   // tree tops: a jagged edge
	float land = smoothstep(hz.a + tips + 0.006, hz.a + tips - 0.006, el);
	// the water: deep dark emerald, then turquoise, near the shore clear with the bottom
	float sh = smoothstep(0.7, 0.97, e);
	float bt = texture(noise_tex, lpos.xz * 0.22).r;
	float bt2 = texture(noise_tex, lpos.xz * 0.9).r;
	vec3 bed = mix(vec3(0.16, 0.17, 0.11), vec3(0.42, 0.41, 0.32), smoothstep(0.42, 0.68, bt));        // stones, sand, mud
	bed *= 0.8 + 0.4 * bt2;
	if (photo > 0.5) {                                     // the photo of a shallow lake bed: only its colour patches
		// (the photo is soft - upscaled from a small crop: read from a coarse mip level, so it gives colour, no blurry detail)
		vec3 gr = textureLod(t_grund, lpos.xz / 6.0 + vec2(bt * 0.6, 0.0), 4.0).rgb;
		vec3 mg = max(textureLod(t_grund, vec2(0.5), 12.0).rgb, vec3(0.01));   // its mean (1 × 1 mip, same colour space)
		bed = mix(bed, bed * gr / mg * 0.7 + gr * 0.45, 0.8);
	}
	vec3 deep = vec3(0.004, 0.06, 0.055);
	vec3 turq = vec3(0.01, 0.2, 0.17);
	vec3 body = mix(deep, turq, smoothstep(0.35, 0.85, e));
	if (wellen_k > 0.001) {                                // natürlicher: weniger gesättigt, das Licht macht den Rest
		body = mix(vec3(0.008, 0.035, 0.036), vec3(0.028, 0.105, 0.098), smoothstep(0.35, 0.85, e));
	}
	body = mix(body, vec3(0.06, 0.2, 0.19), spring * 0.5);
	float see = sh * (0.3 + 0.7 * cosv);
	body = mix(body, bed * vec3(0.55, 0.75, 0.6), see * 0.85);
	body = mix(body, vec3(0.1, 0.22, 0.06), smoothstep(0.94, 1.0, e) * 0.35);        // green rim (algae, grass under water)
	// how much mirror (Fresnel), stronger at a flat view - like the photos: forest and rock mirrored in the lake
	float cosw = cosv;
	if (wellen_k > 0.001) {
		vec3 nw0 = normalize(vec3((wn.x - 0.5) * 2.0, 1.0, (wn.y - 0.5) * 2.0));
		cosw = clamp(dot(nw0, v), 0.0, 1.0);
	}
	float F = 0.03 + 0.97 * pow(1.0 - cosw, 5.0);
	F = clamp(F * 1.15 + 0.08, 0.0, 1.0);
	vec3 lc = pow(hz.rgb, vec3(2.2)) * 0.65;
	if (wellen_k > 0.001) {
		// «5 Wasser»: im Spiegel oben heller Fels (die Gipfel), unten am Ufer dunkel (Wald), dazwischen Dunst
		float up = clamp(el / max(hz.a, 0.02), 0.0, 1.0);
		lc = mix(lc * 0.75, mix(lc, vec3(0.4, 0.4, 0.38), 0.65), smoothstep(0.3, 0.95, up));
		lc = mix(lc, sky_hor * 0.7, 0.18);
	}
	ALBEDO = mix(body, lc, F * land);
	ROUGHNESS = 0.03 + 0.03 * abs(rn);
	if (wellen_k > 0.001) {
		vec3 nw = normalize(vec3((wn.x - 0.5) * 2.0, 1.0, (wn.y - 0.5) * 2.0));     // (Fläche ohne Tangenten: Normale direkt)
		NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nw, 0.0)).xyz);
		ROUGHNESS = 0.02;
	}
	METALLIC = 0.0;
	SPECULAR = 0.5 * (1.0 - land);                      // where the land is in the mirror: no sky in it
	if (wellen_k > 0.001) {
		// Spiegelung aus dem Bild selbst: der gespiegelte Strahl wird durch das Tiefenbild verfolgt (Berge, Wald, Wolken,
		// Hütten); was nicht im Bild ist, kommt aus dem Ufer-Profil und den Himmelsfarben
		vec3 skc = mix(sky_hor, sky_top, pow(clamp(r.y, 0.0, 1.0), 0.45));
		vec3 back = mix(skc, lc, land);
		vec3 rv = reflect(normalize(VERTEX), NORMAL);
		vec3 rw = normalize((INV_VIEW_MATRIX * vec4(rv, 0.0)).xyz);
		if (rw.y < 0.02) {                                     // eine Welle darf nicht ins Wasser hinein spiegeln
			rw = normalize(vec3(rw.x, 0.02, rw.z));
			rv = normalize((VIEW_MATRIX * vec4(rw, 0.0)).xyz);
		}
		float t = 1.0;
		float t_alt = 0.0;
		float hit = 0.0;
		vec2 huv = vec2(0.0);
		for (int i = 0; i < 30; i++) {
			vec3 q = VERTEX + rv * t;
			vec3 suv = bild(PROJECTION_MATRIX, q);
			if (q.z > -0.1 || suv.x < 0.0 || suv.x > 1.0 || suv.y < 0.0 || suv.y > 1.0) {
				break;
			}
			float zs = tiefe_z(INV_PROJECTION_MATRIX, suv.xy, textureLod(tiefe, suv.xy, 0.0).r);
			if (zs > q.z && zs < VERTEX.z * 1.0 + 0.5) {       // Strahl liegt hinter etwas, das jenseits des Wassers steht
				float a0 = t_alt;
				float a1 = t;
				for (int k = 0; k < 6; k++) {
					float m = 0.5 * (a0 + a1);
					vec3 qm = VERTEX + rv * m;
					vec2 um = bild(PROJECTION_MATRIX, qm).xy;
					if (tiefe_z(INV_PROJECTION_MATRIX, um, textureLod(tiefe, um, 0.0).r) > qm.z) {
						a1 = m;
					} else {
						a0 = m;
					}
				}
				huv = bild(PROJECTION_MATRIX, VERTEX + rv * a1).xy;
				hit = 1.0;
				break;
			}
			huv = suv.xy;
			t_alt = t;
			t *= 1.34;
			if (i == 29) {
				hit = 1.0;                                     // bis in den Himmel, ohne Treffer: der Himmel im Bild
			}
		}
		if (hit > 0.5) {
			vec3 b = textureLod(bild_tex, huv, 0.0).rgb;
			b = gl > 0.5 ? pow(b, vec3(2.2)) : b;
			vec2 ed = smoothstep(vec2(0.0), vec2(0.08), huv) * smoothstep(vec2(0.0), vec2(0.08), 1.0 - huv);
			back = mix(back, b, ed.x * ed.y);
		}
		F = clamp(0.03 + 0.97 * pow(1.0 - cosw, 4.0), 0.0, 1.0);
		ALBEDO = body * (1.0 - F);
		float gls = pow(max(dot(rw, sonne_dir), 0.0), 900.0) * 14.0 + pow(max(dot(rw, sonne_dir), 0.0), 90.0) * 0.25;
		EMISSION = back * F + sonne_licht * gls * (0.25 + F);
		SPECULAR = 0.0;
	}
}
