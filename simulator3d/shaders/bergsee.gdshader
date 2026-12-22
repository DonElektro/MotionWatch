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
uniform sampler2D horizon2 : repeat_enable, filter_linear;   // Land rund um den See: u = Richtung, v = Höhenwinkel 0 … 45°
uniform float spiegel = 1.0;          // (grafik_natur.gd setzt es; 1 = Land im Spiegel aus dem Ufer-Profil)
uniform float gl = 1.0;               // (nicht mehr gebraucht, grafik_natur.gd setzt es weiter)
uniform int helfer_ebene = 128;       // main.HELPER_LAYER: nur die grosse Ansicht sieht sie -> nur dort bewegen sich die Wellen
uniform vec3 sonne_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 sonne_licht : source_color = vec3(0.0);
uniform vec3 sky_top : source_color = vec3(0.25, 0.45, 0.8);
uniform vec3 sky_hor : source_color = vec3(0.7, 0.78, 0.88);

varying vec3 lpos;
varying vec3 lcam;
varying float e;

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
	float gust = 0.0;
	float fern_k = 1.0;
	if (wellen_k > 0.001) {
		// die Kameras von MoveEye sehen den See still (keine künstliche Bewegung im Bild, wie bisher): Zeit nur in der grossen Ansicht
		float tz = (int(CAMERA_VISIBLE_LAYERS) & helfer_ebene) != 0 ? TIME : 0.0;
		vec2 dr = vec2(0.8, 0.35) * (0.25 + wind_k);
		vec3 a = texture(wellen, lpos.xz * 0.047 + tz * dr * 0.02).rgb;
		vec3 b = texture(wellen, lpos.xz * 0.131 - tz * dr.yx * 0.03 + vec2(0.4, 0.17)).rgb;
		vec3 c = texture(wellen, lpos.xz * 0.011 + tz * dr * 0.006 + vec2(0.7)).rgb;
		wn = normalize((a + b * 0.7 + c * 0.6) / 2.3 * 2.0 - 1.0);
		// Windflecken: Stellen mit mehr Kräuselung, dazwischen glatt (dort spiegelt der See fast wie Glas)
		gust = smoothstep(0.35, 0.75, texture(noise_tex, lpos.xz * 0.006 + tz * dr * 0.002).r);
		// in der Ferne ruhig (dort mittelt das Auge die Wellen): kein Körnen am fernen Ufer
		fern_k = mix(1.0, 0.22, smoothstep(25.0, 160.0, length(lcam - lpos)));
		float k = wellen_k * (0.3 + 0.7 * gust) * (0.4 + wind_k) * 0.3 * fern_k;   // flache Wellen (wenige Grad)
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
		// «5 Wasser»: der See als Spiegel. Der gespiegelte Blick wird von den Wellen abgelenkt (flach gesehen ziehen sie das
		// Spiegelbild in die Länge); wo er auf das Land trifft (Ufer-Profil), kommt dessen Farbe im Tageslicht, sonst der
		// Himmel mit Wolken und Sonne aus der Umgebung (Glanz von Godot). Senkrecht nach unten sieht man ins Wasser.
		vec3 nw = normalize(vec3((wn.x - 0.5) * 2.0, 1.0, (wn.y - 0.5) * 2.0));     // (Fläche ohne Tangenten: Normale direkt)
		NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nw, 0.0)).xyz);
		vec3 rr = reflect(-v, normalize(mix(vec3(0.0, 1.0, 0.0), nw, 2.2)));        // Wellen lenken den Spiegel sichtbar ab
		rr.y = max(rr.y, 0.004);
		rr = normalize(rr);
		float az2 = atan(rr.x, rr.z);
		float el2 = asin(clamp(rr.y, -1.0, 1.0)) / 0.7853982;                      // 1 = 45°
		// Berg und Waldrand im Spiegel: das Land in dieser Richtung und Höhe (flach gesehen in die Länge gezogen, wie echt)
		// (Runde 3: vom Ufer aus ist der Spiegel-Winkel fast überall unter 3° - dort steht nur der Waldstreifen, darum war der
		// halbe See dunkel. Der Blick in den Spiegel wird deshalb steiler gelesen: der helle Berg reicht weit ins Wasser hinaus,
		// der Wald bleibt ein schmaler dunkelgrüner Streifen am fernen Ufer)
		float elq = el2 * 3.0 + 0.045;
		vec4 hz2 = texture(horizon2, vec2(az2 / 6.2831853 + 0.5, clamp(elq, 0.01, 0.99)));
		float land2 = hz2.a * (1.0 - smoothstep(0.9, 0.99, elq));
		vec3 licht = sky_hor * 0.6 + sky_top * 0.3 + sonne_licht * 0.6;             // Tageslicht auf dem Land gegenüber
		vec3 fern = pow(hz2.rgb, vec3(1.25)) * licht * 0.75;                        // Spiegel ~ 60 … 80 % des Motivs
		fern = mix(fern, sky_hor * 0.8, 0.1 + 0.3 * (1.0 - fern_k));                // weit draussen weich: Luft, gemittelte Wellen
		F = clamp(0.02 + 0.98 * pow(1.0 - mix(cosv, cosw, 0.5), 5.0), 0.0, 1.0);   // (halbe Wellenstärke: keine Flecken im Spiegel)
		// das Wasser selbst: klar und grünblau, im Tiefen dunkel; es nimmt das Licht des Himmels an (nicht giftgrün, nicht schwarz)
		vec3 tief = mix(vec3(0.015, 0.075, 0.095), vec3(0.04, 0.19, 0.2), smoothstep(0.3, 0.9, e));    // Bergsee: blaugrün
		tief = mix(tief, vec3(0.08, 0.22, 0.21), spring * 0.5);
		float bg = dot(bed, vec3(0.33));
		float g1 = texture(noise_tex, lpos.xz * 0.83).r;                              // feiner Kies, stufenlos (kein Schwellwert = keine Zellen)
		float g2 = texture(noise_tex, lpos.zx * 2.9 + vec2(0.3)).r;
		vec3 kies = mix(vec3(0.23, 0.23, 0.19), vec3(0.34, 0.33, 0.275), g1 * 0.6 + g2 * 0.4);
		vec3 grund = mix(kies, vec3(bg), 0.2) * vec3(0.8, 0.92, 0.86);                // Grund, leicht türkis getönt
		float klar = smoothstep(0.86, 0.995, e);                                      // ganz am Ufer: durchsichtig bis zum Grund
		vec3 wasser = mix(tief, grund, clamp(see * 0.8 + klar * 0.6, 0.0, 0.96));
		F *= 1.0 - 0.6 * klar;
		wasser = mix(wasser, vec3(0.1, 0.17, 0.09), smoothstep(0.95, 1.0, e) * 0.2);
		ALBEDO = wasser * (1.0 - F);
		EMISSION = fern * F * land2 * spiegel + wasser * (sky_hor * 0.4 + sky_top * 0.35) * (1.0 - F) * 0.8;
		ROUGHNESS = 0.03 + 0.05 * gust * fern_k;
		SPECULAR = 0.5 * (1.0 - land2 * spiegel);            // wo Land im Spiegel steht: kein Himmel darin
	}
}
