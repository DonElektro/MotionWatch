// Sky of the 3D simulator (3D-3.33): colour gradient, sun with halo, moon, stars at night and moving clouds.
// Runs in the Compatibility (OpenGL) renderer and in Forward+ (Vulkan).
shader_type sky;

uniform vec3 top_color : source_color = vec3(0.25, 0.45, 0.8);
uniform vec3 horizon_color : source_color = vec3(0.7, 0.78, 0.88);
uniform vec3 ground_color : source_color = vec3(0.1, 0.12, 0.08);
uniform float energy = 1.0;
uniform float cloud_cover = 0.3;      // 0 = clear … 1 = overcast
uniform vec3 cloud_light : source_color = vec3(1.0);
uniform vec3 cloud_shadow : source_color = vec3(0.55, 0.6, 0.68);
uniform float night = 0.0;            // 0 = day … 1 = night (stars)
uniform vec2 wind = vec2(0.004, 0.0015);
uniform float moon_phase = 0.5;       // 3D-3.98: 0 = new moon, 0.5 = full moon, 1 = new moon again
uniform float detail = 1.0;           // 0 = no clouds / stars (simple graphics)
// «Licht & Nacht» (licht.gd): the moon from its real place (not a light of the sky any more), stars turn with the sky,
// fewer and fainter stars in the twilight, under the glow of a town and next to a bright moon
uniform vec3 moon_dir = vec3(0.0, -1.0, 0.0);   // direction to the moon (world); below the horizon = not drawn
uniform float moon_vis = -1.0;        // -1 = old way (LIGHT1 = moonlight); 0 … 1 brightness of the disk
uniform float star_vis = -1.0;        // -1 = old way (night × clear sky); 0 … 1 how bright the stars are
uniform float star_lim = 1.0;         // 0 … 1 share of the stars you can see (1 = all of a dark sky)
uniform mat3 star_rot = mat3(1.0);    // world direction -> sky of the stars (sidereal time, latitude)

float hash3(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.71, 0.113, 0.419));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float hash2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

uniform float milky = 0.0;            // Bergtal (bergtal_aussicht.gd): the Milky Way in a clear mountain night, 0 = none
// «Bergtal wie auf den Fotos» (bergtal_landschaft.gd, nicht in Lite; 0 = genau wie bisher, alle anderen Szenen):
uniform float cumulus = 0.0;          // Quellwolken: hoch aufgetürmt, oben hell, unten flach und grauer
uniform float contrails = 0.0;        // Kondensstreifen (zwei, drei lange dünne Linien, ziehen langsam mit)
uniform float rays = 0.0;             // leichte Sonnenstrahlen im Dunst um die Sonne (stehen still)
uniform float dusk_band = 0.0;        // Abend: Gelb am Horizont, darüber Blaugrau

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash2(i), b = hash2(i + vec2(1.0, 0.0)), c = hash2(i + vec2(0.0, 1.0)), d = hash2(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
	float s = 0.0, a = 0.5;
	for (int i = 0; i < 5; i++) {
		s += a * vnoise(p);
		p = p * 2.03 + vec2(1.7, 9.2);
		a *= 0.5;
	}
	return s;
}

// F2 «echte Inhalte» (inhalte.gd, 31.10.2026): Foto-Himmel (HDRI, CC0) am Tag (a) und in der Dämmerung (b).
// hdri_mix_* = 0: genau wie bisher. Der Himmel wird so gedreht, dass die Sonne des Fotos dort steht, wo die Sonne
// der Simulation steht; zu helle Stellen (die Sonne des Fotos) werden gekappt – die Sonne zeichnet der Shader selbst.
uniform sampler2D hdri_a : filter_linear, repeat_enable, hint_default_black;
uniform sampler2D hdri_b : filter_linear, repeat_enable, hint_default_black;
uniform float hdri_mix_a = 0.0;
uniform float hdri_mix_b = 0.0;
uniform float hdri_rot_a = 0.0;       // Drehung (Anteil einer Runde)
uniform float hdri_rot_b = 0.0;
uniform float hdri_gain_a = 1.0;      // Helligkeit angleichen
uniform float hdri_gain_b = 1.0;
uniform float hdri_cap_a = 3.0;       // höchstens so hell (nach gain)
uniform float hdri_cap_b = 3.0;
uniform float hdri_low_a = -0.06;    // erst ab dieser Höhe (sin) das Foto: Bäume / Häuser am Horizont des Fotos bleiben weg
uniform float hdri_low_b = -0.06;

vec3 hdri_at(sampler2D t, vec3 d, float rot, float gain, float cap) {
	float u = atan(d.x, -d.z) / 6.2831853 + 0.5;
	float v = acos(clamp(d.y, -1.0, 1.0)) / 3.1415927;
	vec3 c = textureLod(t, vec2(fract(u + rot), v), 0.0).rgb * gain;
	return min(c, vec3(cap));
}


// «Grafik Himmel» (grafik_natur.gd, 21.12.2026; 0 = genau wie bisher, Lite und alle alten Werte): echte Wolken (Lichtweg durch
// eine Wolkenschicht 1,5 … 2,5 km über dem Auge, Schatten in der Wolke, Silberrand im Gegenlicht, Morgen- und Abendrot auf den
// Unterseiten), Himmelsfarbe nach dem Sonnenstand (Glühen über der Sonne, Gegendämmerung mit Erdschatten auf der anderen Seite),
// Dunst am Horizont. wolken_q: 0 = die bisherigen flachen Wolken, 1 = Normal (wenige Schritte), 2 = Hoch, 3 = Ultra.
uniform float atmo = 0.0;              // 0 … 1 die neue Himmelsfarbe
uniform float wolken_q = 0.0;
uniform sampler3D wolken_tex : repeat_enable, filter_linear;      // Rauschen 3D (Quellformen), gekachelt
uniform sampler2D wolken_karte : repeat_enable, filter_linear;    // Rauschen 2D: wo Wolken sind (gross)
uniform vec3 sonne_dir = vec3(0.0, 1.0, 0.0);   // Richtung zur Sonne (auch knapp unter dem Horizont)
uniform vec3 sonne_licht : source_color = vec3(1.0);              // Farbe der Sonne oben in der Luft (rot am Abend), mal Stärke
uniform vec3 himmel_licht : source_color = vec3(0.5, 0.6, 0.8);   // Licht des Himmels auf den Wolken (von oben)
uniform vec3 boden_licht : source_color = vec3(0.3, 0.3, 0.3);    // Licht vom Boden / Dunst auf den Unterseiten
uniform vec2 wolken_weg = vec2(0.0);   // Verschiebung der Wolken (m, wächst mit dem Wind)
uniform float wolken_dicht = 1.0;      // Dichte (Regen / Schnee: dunkler, dicker)
uniform float dunst = 0.3;             // Dunst am Horizont (0 … 1)

float wk_karte(vec2 wp) {
	float m = textureLod(wolken_karte, wp, 0.0).r * 0.78 + textureLod(wolken_karte, wp * 2.7 + vec2(0.37, 0.71), 0.0).r * 0.22;
	return clamp((m - 0.25) / 0.5, 0.0, 1.0);
}

float wk_dens(vec3 p, float cov, float q, float tm) {
	// p: Meter vom Auge (y = über dem Auge), Schicht 1500 … 2500 m; flache Basis, runde Köpfe, grössere Wolken höher
	float hy = (p.y - 1500.0) / 1000.0;
	vec2 wp = (p.xz + wolken_weg) * 0.00006;
	float m = wk_karte(wp);
	float thr = 1.0 - cov;
	float shape = smoothstep(thr - 0.1, thr + 0.25, m);
	// die Höhe wächst mit der Grösse: kleine Wolken bleiben flach (sonst stehen am Horizont lauter «Türmchen»)
	float top = clamp(0.1 + (m - thr + 0.1) * (1.6 + 1.6 * cov), 0.1, 1.0);
	float prof = smoothstep(0.0, 0.05, hy) * (1.0 - smoothstep(top * 0.5, top, hy));
	float base = shape * prof;
	if (base < 0.02) {
		return 0.0;
	}
	vec3 tp = vec3(p.x + wolken_weg.x, p.y, p.z + wolken_weg.y);
	float n = textureLod(wolken_tex, tp * 0.0016, 0.0).r;
	float d = base - (1.0 - n) * (0.42 - 0.2 * cov) * (0.6 + 0.6 * hy);   // oben mehr Blumenkohl, unten flach
	if (q > 1.2 && d > -0.1 && d < 0.35) {
		float n2 = textureLod(wolken_tex, tp * 0.0047 + vec3(0.0, tm * 0.003, 0.0), 0.0).r;
		d -= (1.0 - n2) * 0.13;                            // feine, ausgefranste Ränder
	}
	return clamp(d * 2.2, 0.0, 1.0) * wolken_dicht;
}

float hg(float c, float g) {
	float g2 = g * g;
	return (1.0 - g2) / (12.566 * pow(max(1.0 + g2 - 2.0 * g * c, 1e-4), 1.5));
}

// die Wolken entlang der Blickrichtung d (nur nach oben): rgb = Licht, a = wie viel vom Himmel dahinter durchkommt
vec4 wolken(vec3 d, float cov, float q, float tm) {
	if (d.y < 0.02) {
		return vec4(0.0, 0.0, 0.0, 1.0);
	}
	float t0 = 1500.0 / d.y;
	float hmax = clamp(0.1 + (cov + 0.1) * (1.6 + 1.6 * cov), 0.1, 1.0);    // so hoch reichen die Wolken höchstens (wk_dens)
	float t1 = (1500.0 + 1000.0 * hmax) / d.y;
	t1 = min(t1, t0 + 5000.0);
	if (t0 > 60000.0) {
		return vec4(0.0, 0.0, 0.0, 1.0);
	}
	// flach zum Horizont ist der Weg durch die Schicht lang: dort mehr Schritte (sonst «Scheiben»)
	float lo = 1.0 - smoothstep(0.05, 0.5, d.y);
	int n = int(q > 2.5 ? mix(40.0, 72.0, lo) : (q > 1.5 ? mix(28.0, 52.0, lo) : (q > 0.9 ? mix(16.0, 30.0, lo) : 6.0)));
	int nl = q > 2.5 ? 4 : (q > 1.5 ? 3 : (q > 0.9 ? 2 : 1));
	float dt = (t1 - t0) / float(n);
	float jit = fract(sin(dot(d.xz * 731.0 + d.y * 37.0, vec2(12.9898, 78.233))) * 43758.5453);
	vec3 L = normalize(sonne_dir + vec3(0.0, 0.02, 0.0));
	float c = dot(d, L);
	float ph = mix(hg(c, 0.62), hg(c, -0.18), 0.3) * 6.0 + 0.25;     // hell zur Sonne hin (Silberrand), etwas zurück
	jit = 0.5 + (jit - 0.5) * mix(0.12, 0.6, lo);          // oben fast keine Körnung (die Schicht ist dort dünn im Blick)
	ph = min(ph, 1.7);                                     // kein ausgebrannter Fleck neben der Sonne
	float T = 1.0;
	vec3 acc = vec3(0.0);
	float sig = 0.0095;                                     // Dichte -> Auslöschung pro m
	for (int i = 0; i < 72; i++) {
		if (i >= n || T < 0.02) {
			break;
		}
		float t = t0 + (float(i) + jit) * dt;
		vec3 p = d * t;
		float de = wk_dens(p, cov, q > 0.9 ? 2.0 : 0.0, tm);
		if (de > 0.003) {
			// zur Sonne: wie viel Wolke liegt dazwischen
			float od = 0.0;
			float ls = nl < 3 ? (nl < 2 ? 250.0 : 140.0) : 70.0;
			for (int k = 0; k < 5; k++) {
				if (k >= nl) {
					break;
				}
				od += wk_dens(p + L * ls * (float(k) + 0.5), cov, 1.0, tm) * ls;
				ls *= nl < 3 ? 2.6 : 1.8;
			}
			float ts = exp(-od * sig * 0.85);
			float tm2 = 0.3 * exp(-od * sig * 0.15);              // Licht, das in der Wolke mehrfach gestreut wird (ohne Vorwärts-Glanz)
			float powder = 1.0 - exp(-de * 7.0);
			float hy = clamp((p.y - 1500.0) / 1000.0, 0.0, 1.0);
			vec3 amb = mix(boden_licht, himmel_licht, 0.2 + 0.8 * hy) * (0.42 + 0.58 * hy) * (0.5 + 0.5 * exp(-de * 2.5));
			vec3 Li = sonne_licht * (ts * ph + tm2 * 0.55) * mix(0.5, 1.0, powder) + amb;
			float a = 1.0 - exp(-de * sig * dt);
			acc += T * a * Li;
			T *= 1.0 - a;
		}
	}
	// weit weg: im Dunst verschwinden
	float far = exp(-t0 * 0.00006) * smoothstep(0.02, 0.08, d.y);
	return vec4(acc * far, mix(1.0, T, far));
}

// Normal (wolken_q = 1) und das Licht-Abbild: dieselben Wolken als EINE Schicht (5 Textur-Zugriffe, billiger als die alten
// gerechneten Wolken): Form aus der Wolkenkarte, Ränder angefressen, Licht aus einer zweiten Probe Richtung Sonne (Sonnenseite
// hell, Kern und Schattenseite grau), Morgen- / Abendrot über sonne_licht.
vec4 wolken_flach(vec3 d, float cov) {
	if (d.y < 0.02) {
		return vec4(0.0, 0.0, 0.0, 1.0);
	}
	float t0 = 1800.0 / d.y;
	if (t0 > 60000.0) {
		return vec4(0.0, 0.0, 0.0, 1.0);
	}
	vec2 p = d.xz * t0 + wolken_weg;
	float thr = 1.0 - cov;
	float m = wk_karte(p * 0.00006);
	float de = (m - thr + 0.1) * 3.2;
	if (de <= 0.0) {
		return vec4(0.0, 0.0, 0.0, 1.0);
	}
	// (Runde 3: das «Stoffmuster» kam vom 3D-Rauschen - 64³ Zellen, hier viel zu stark vergrössert. Die eine Schicht nimmt
	// darum nur noch die glatte Wolkenkarte, in zwei weiteren Grössen: weich, kein Gitter)
	float n = textureLod(wolken_karte, p * 0.00006 * 4.7 + vec2(0.13, 0.57), 0.0).r;
	float n2 = textureLod(wolken_karte, p.yx * 0.00006 * 11.3 + vec2(0.71, 0.29), 0.0).r;
	de = clamp((de - (1.0 - n) * (0.5 - 0.25 * cov) - (1.0 - n2) * 0.1) * 1.05, 0.0, 1.0) * min(wolken_dicht, 1.4);
	if (de <= 0.003) {
		return vec4(0.0, 0.0, 0.0, 1.0);
	}
	vec3 L = normalize(sonne_dir + vec3(0.0, 0.02, 0.0));
	vec2 lo = L.xz / max(L.y, 0.3) * 260.0;                 // ein Stück Richtung Sonne: liegt dort Wolke, ist hier Schatten
	float m2 = wk_karte((p + lo) * 0.00006);
	float d2 = clamp((m2 - thr + 0.1) * 3.2 - 0.25, 0.0, 1.0);
	float c = dot(d, L);
	float ph = min(mix(hg(c, 0.62), hg(c, -0.18), 0.3) * 6.0 + 0.25, 1.7);
	float ts = exp(-d2 * 1.2 - de * 0.3);
	// von unten gesehen: der dicke Kern ist die graue Unterseite, die dünnen Ränder leuchten; die Farbe der tiefen Sonne sitzt
	// im Kern (Unterseite), die Ränder und alles Dünne nehmen das Licht des Himmels an (entsättigt, nicht «aufgeklebt»)
	float kern = smoothstep(0.15, 0.9, (m - thr + 0.1) * 3.2 - 0.35);     // (aus der glatten Karte: keine Flecken in der Wolke)
	float sg = dot(sonne_licht, vec3(0.3, 0.5, 0.2));
	vec3 sl2 = mix(mix(sonne_licht, vec3(sg), 0.45), sonne_licht, kern);
	// geschlossene Decke: von unten hell-grau (viel Streulicht), nicht eine dunkle Platte
	vec3 amb = mix(boden_licht, himmel_licht, 0.45) * (0.6 + 0.3 * (1.0 - de)) * (1.0 + 0.9 * cov);
	vec3 Li = (sl2 * (ts * ph + 0.16 + 0.1 * cov) * (1.0 - 0.3 * kern) + amb * (1.0 - 0.15 * kern)) * (0.94 + 0.1 * n);
	float al = 1.0 - exp(-de * 2.6);                        // weicher Rand
	float far = exp(-t0 * 0.00006) * smoothstep(0.02, 0.08, d.y);
	return vec4(Li * al * far, 1.0 - al * far);
}

void sky() {
	vec3 d = normalize(EYEDIR);
	float h = d.y;
	vec3 col;
	if (h >= 0.0) {
		col = mix(horizon_color, top_color, pow(clamp(h, 0.0, 1.0), 0.45));
	} else {
		col = mix(horizon_color, ground_color, clamp(-h * 5.0, 0.0, 1.0));
	}
	if (dusk_band > 0.001) {
		// the evening sky of the photos: a yellow band at the horizon (stronger toward the sun), blue-grey above
		float toward = LIGHT0_ENABLED ? 0.55 + 0.45 * max(dot(normalize(d.xz + vec2(1e-4)), normalize(LIGHT0_DIRECTION.xz + vec2(1e-4))), 0.0) : 0.7;
		vec3 dusk = mix(vec3(1.0, 0.78, 0.4) * (0.55 + 0.45 * toward), vec3(0.36, 0.43, 0.54), smoothstep(0.0, 0.4, max(h, 0.0)));
		col = mix(col, dusk * max(energy, 0.25) * 0.9, dusk_band * 0.85 * step(-0.02, h));
	}
	vec3 atmo_add = vec3(0.0);                               // (nach «energy» dazu: Glühen, blaue Stunde)
	if (atmo > 0.001) {
		// Himmelsfarbe nach dem Sonnenstand: tagsüber am Horizont heller Dunst, um die Sonne Glanz (Mie); in der Dämmerung über
		// der Sonne Gelb-Orange-Rot, gegenüber der rosa Gürtel über dem blaugrauen Erdschatten
		vec3 sd3 = normalize(sonne_dir);
		float se = sd3.y;
		float hp = max(h, 0.0);
		float toward = 0.5 + 0.5 * dot(normalize(d.xz + vec2(1e-5)), normalize(sd3.xz + vec2(1e-5)));
		float tw = smoothstep(0.3, 0.02, se) * smoothstep(-0.2, -0.03, se);           // Dämmerung (Sonne ~ -11° … 17°)
		float dayk = smoothstep(-0.1, 0.15, se);
		vec3 a0 = col;
		vec3 g0 = vec3(0.0);
		// Dunst am Horizont (tagsüber weisslich, abends warm)
		vec3 haze = mix(vec3(0.78, 0.84, 0.9), vec3(1.0, 0.72, 0.45), tw) * dayk * max(energy, 0.2);
		a0 = mix(a0, haze, dunst * exp(-hp * 9.0) * 0.55 * (1.0 - cloud_cover * 0.6));
		// Glühen über der Sonne: unten rot, darüber orange, gelb
		float low = exp(-hp * mix(9.0, 4.0, toward));
		vec3 glow = mix(vec3(0.95, 0.28, 0.08), vec3(1.0, 0.62, 0.25), smoothstep(0.0, 0.12, hp));
		glow = mix(glow, vec3(1.0, 0.85, 0.55), smoothstep(0.1, 0.35, hp));
		g0 += glow * tw * pow(toward, 2.5) * low * 0.75 * (1.0 - cloud_cover * 0.75) * smoothstep(-0.2, -0.08, se) * step(-0.02, h);
		// blaue Stunde: der Himmel oben bleibt nach Sonnenuntergang noch tiefblau
		g0 += vec3(0.04, 0.08, 0.19) * smoothstep(-0.2, -0.03, se) * smoothstep(0.12, -0.02, se) * (0.5 + 0.5 * hp) * (1.0 - cloud_cover * 0.6) * step(-0.02, h);
		// Gegendämmerung: rosa Gürtel (Venusgürtel) über dem Erdschatten, nur knapp vor / nach dem Sonnenuntergang
		float anti = pow(1.0 - toward, 2.0);
		float belt_h = 0.05 + 0.25 * clamp(-se * 3.0, 0.0, 0.6);
		float belt = smoothstep(belt_h - 0.06, belt_h, hp) * (1.0 - smoothstep(belt_h + 0.02, belt_h + 0.2, hp));
		float shade = 1.0 - smoothstep(0.0, belt_h - 0.03, hp);
		float tw2 = smoothstep(0.12, 0.0, se) * smoothstep(-0.16, -0.01, se);
		g0 += vec3(0.32, 0.17, 0.22) * belt * anti * tw2 * 0.8 * (1.0 - cloud_cover * 0.7);
		a0 = mix(a0, vec3(0.2, 0.24, 0.36) * max(energy, 0.3), shade * anti * tw2 * 0.45 * (1.0 - cloud_cover * 0.7));
		// Glanz um die Sonne (auch tagsüber, Dunst)
		float sdot = max(dot(d, sd3), 0.0);
		a0 += sonne_licht * (pow(sdot, 12.0) * 0.12 + pow(sdot, 90.0) * 0.18) * dunst * (1.0 - cloud_cover * 0.8) * step(-0.05, h);
		col = mix(col, a0, atmo);
		atmo_add = g0 * atmo;
	}
	float hs = 0.0;                                          // how much of the photo sky
	float wa = hdri_mix_a * smoothstep(hdri_low_a, hdri_low_a + 0.18, h);
	float wb = hdri_mix_b * smoothstep(hdri_low_b, hdri_low_b + 0.18, h);
	float hw = wa + wb;
	if (hw > 0.001) {
		vec3 hc = vec3(0.0);
		if (wa > 0.001) {
			hc += hdri_at(hdri_a, d, hdri_rot_a, hdri_gain_a, hdri_cap_a) * wa;
		}
		if (wb > 0.001) {
			hc += hdri_at(hdri_b, d, hdri_rot_b, hdri_gain_b, hdri_cap_b) * wb;
		}
		hc /= max(hw, 0.001);
		hs = min(hw, 1.0);
		col = mix(col, hc, hs);
	}
	float sun_vis = 0.0;
	vec3 sun_col = vec3(0.0);
	if (LIGHT0_ENABLED) {
		float sd = dot(d, LIGHT0_DIRECTION);
		sun_col = LIGHT0_COLOR;
		sun_vis = clamp(LIGHT0_ENERGY, 0.0, 2.0);
		float disk = smoothstep(0.99955, 0.99975, sd);
		float halo = pow(max(sd, 0.0), 300.0) * 0.8 + pow(max(sd, 0.0), 24.0) * 0.18;
		float hz = pow(max(sd, 0.0), 6.0) * 0.25 * (1.0 - clamp(h * 3.0, 0.0, 1.0));     // warm glow round the sun near the horizon
		col += sun_col * (disk * 12.0 + halo + hz) * sun_vis * (1.0 - cloud_cover * 0.85);
		if (rays > 0.001 && detail > 0.5 && sd > 0.8) {
			// light shafts in the haze round the sun: soft streaks by the angle round the sun (no movement)
			vec3 ax = normalize(cross(LIGHT0_DIRECTION, vec3(0.0, 1.0, 0.0)) + vec3(1e-4));
			vec3 ay = cross(ax, LIGHT0_DIRECTION);
			float ang = atan(dot(d, ay), dot(d, ax));
			float st = vnoise(vec2(ang * 7.0, 1.3)) * vnoise(vec2(ang * 17.0, 4.1));
			col += sun_col * sun_vis * rays * smoothstep(0.82, 0.998, sd) * smoothstep(0.1, 0.6, st) * 0.06 * (1.0 - cloud_cover);
		}
	}
	col *= energy;
	col += atmo_add;
	col += vec3(0.010, 0.016, 0.034) * night * (0.4 + 0.6 * clamp(h * 2.0, 0.0, 1.0)) * (1.0 - cloud_cover * 0.5);   // the night sky is deep blue, not black
	bool own_moon = moon_vis >= 0.0;
	vec3 mdir = own_moon ? normalize(moon_dir) : LIGHT1_DIRECTION;
	if ((own_moon && moon_vis > 0.0 && mdir.y > -0.03) || (!own_moon && LIGHT1_ENABLED)) {   // the moon (not darkened with the sky)
		float md = dot(d, mdir);
		float mdisk = smoothstep(0.99965, 0.9998, md);
		vec3 mr = normalize(cross(mdir, vec3(0.0, 1.0, 0.0)) + vec3(1e-4));
		vec3 mu = cross(mr, mdir);
		vec3 off = d - md * mdir;
		float mx = dot(off, mr) / 0.0195, my = dot(off, mu) / 0.0195;
		float lit = 0.5 - 0.5 * cos(moon_phase * 6.2832);              // lit part of the disk
		float edge = (1.0 - 2.0 * lit) * sqrt(max(0.0, 1.0 - my * my));
		float sx = moon_phase < 0.5 ? mx : -mx;                          // waxing: lit on the right
		mdisk *= mix(0.04, 1.0, smoothstep(edge - 0.08, edge + 0.08, sx));
		float mv = own_moon ? moon_vis : night;
		float mlit = own_moon ? mix(0.15, 1.0, lit) : 1.0;              // a thin crescent glows less round itself
		col += vec3(0.85, 0.88, 0.95) * mdisk * 1.6 * mv * (1.0 - cloud_cover) * step(-0.01, h) + vec3(0.4, 0.45, 0.6) * pow(max(md, 0.0), 120.0) * 0.12 * mv * mlit * (1.0 - 0.6 * cloud_cover);
	}
	if (detail > 0.5 && h > 0.0) {
		// stars: small dots that twinkle a little, only at night and where there are no clouds
		vec3 p = (star_rot * d) * 220.0;
		vec3 cell = floor(p);
		float r = hash3(cell);
		float thr = mix(0.9993, 0.993, clamp(star_lim, 0.0, 1.0));      // light pollution / twilight: only the bright ones
		float star = step(thr, r) * smoothstep(0.5, 0.0, length(fract(p) - 0.5)) * (0.35 + 2.6 * pow((r - 0.993) / 0.007, 3.0));
		// (no twinkling: a camera does not see it, and it would look like movement)
		float sv = star_vis >= 0.0 ? star_vis : night * (1.0 - cloud_cover);
		col += vec3(0.9, 0.93, 1.0) * star * sv * smoothstep(0.02, 0.2, h) * 2.2;
		if (milky > 0.01) {
			// the Milky Way: a soft band along a great circle, patchy (dust lanes), with many faint stars in it
			float bd = dot(d, normalize(vec3(0.42, 0.55, 0.72)));
			float band = exp(-bd * bd / 0.018);
			float cloud = fbm(vec2(atan(d.z, d.x) * 4.0, bd * 9.0)) ;
			float lane = smoothstep(0.35, 0.75, fbm(vec2(atan(d.z, d.x) * 7.0 + 3.0, bd * 22.0)));
			vec3 q = d * 520.0;
			float r2 = hash3(floor(q));
			float fs = step(0.975, r2) * smoothstep(0.5, 0.0, length(fract(q) - 0.5)) * 0.6;
			float mk = milky * night * (1.0 - cloud_cover) * smoothstep(0.02, 0.25, h);
			col += (vec3(0.55, 0.6, 0.75) * band * cloud * (1.0 - 0.6 * lane) * 0.05 + vec3(0.85, 0.9, 1.0) * fs * band * 1.4) * mk;
		}
		if (wolken_q > 0.5) {
			// echte Wolken (Licht durch die Schicht); im Licht-Abbild des Himmels (Cubemap) mit wenigen Schritten
			float wcov = clamp(0.17 + 0.83 * pow(cloud_cover, 2.5), 0.0, 1.0);
			vec4 wk;
			if (AT_CUBEMAP_PASS || wolken_q < 1.5) {            // Normal und das Licht-Abbild (Cubemap): eine Schicht
				wk = wolken_flach(d, wcov);
			} else {
				wk = wolken(d, wcov, wolken_q, TIME);
			}
			float hold = 1.0 - hs * 0.9;
			col = col * mix(1.0, wk.a, hold) + wk.rgb * hold;
		}
		if (wolken_q <= 0.5) {
			// clouds: noise on a high plane, moving with the wind
			vec2 uv = d.xz / (h + 0.06) * 0.55 + wind * TIME;
			float n = fbm(uv * 1.3);
			float cov = clamp(cloud_cover, 0.0, 1.0);
			float c = smoothstep(0.78 - cov * 0.55, 1.02 - cov * 0.45, n);
			float shade = fbm(uv * 1.3 + vec2(0.08, 0.05));      // lighter on the side of the sun
			vec3 cc = mix(cloud_shadow, cloud_light, clamp(0.55 + (n - shade) * 3.0, 0.0, 1.0));
			cc += sun_col * sun_vis * 0.25 * pow(max(dot(d, LIGHT0_DIRECTION), 0.0), 8.0);
			float fade = smoothstep(0.0, 0.12, h);
			col = mix(col, cc * energy, c * fade * (0.55 + 0.45 * cov) * (1.0 - hs * 0.9));
		}
		if (cumulus > 0.001 && wolken_q <= 0.5) {
			// cumulus: separate puffs, lower in the sky, bright tops and grey flat bases
			vec2 uq = d.xz / (h + 0.06) * 0.42 + wind * TIME * 0.6 + vec2(3.7, 1.9);   // a high layer (small near the horizon)
			float base = fbm(uq * 3.0) + 0.05 * (vnoise(uq * 22.0) - 0.5);   // cauliflower edges
			float thr = 0.6 - 0.06 * cumulus;
			float puff = smoothstep(thr, thr + 0.018, base);                 // sharp edges
			float top = fbm(uq * 3.0 - normalize(d.xz + vec2(1e-4)) * 0.05);   // the side toward the zenith
			float lit = clamp(0.55 + (base - top) * 8.0 + 2.5 * (base - thr) + 0.2 * max(dot(d, LIGHT0_DIRECTION), 0.0), 0.0, 1.0);
			vec3 cu = mix(cloud_shadow * 0.85, cloud_light * 1.1, lit);
			float band = smoothstep(0.1, 0.22, h) * (1.0 - smoothstep(0.55, 0.85, h) * 0.5);   // not low at the horizon
			col = mix(col, cu * energy, puff * band * min(1.0, cumulus * 1.3) * (1.0 - hs * 0.9));
		}
		if (contrails > 0.001) {
			float tr = 0.0;
			for (int k = 0; k < 3; k++) {
				float fk = float(k);
				vec3 n = normalize(vec3(sin(fk * 2.1 + 0.4 + TIME * 0.0004), 0.18 + 0.12 * fk, cos(fk * 2.1 + 0.4 + TIME * 0.0004)));
				float dl = abs(dot(d, n));
				float along = vnoise(vec2(dot(d, cross(n, vec3(0.0, 1.0, 0.0))) * 9.0 + fk * 5.0, fk));
				float w = 0.0015 + 0.0025 * along;
				tr += smoothstep(w, 0.0, dl) * smoothstep(0.25, 0.6, along) * (0.6 + 0.4 * fk / 2.0);
			}
			col = mix(col, cloud_light * energy * 1.02, clamp(tr, 0.0, 1.0) * contrails * 0.4 * smoothstep(0.1, 0.3, h));
		}
	}
	COLOR = col;
}
